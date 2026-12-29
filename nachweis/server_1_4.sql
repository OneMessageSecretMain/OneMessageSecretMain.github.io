-- onemessagesecret: Update auf Server Version 1.4
-- Im Supabase SQL Editor einfügen und "Run" drücken. Darf mehrmals laufen. Löscht keine Nachrichten und keine IDs.
-- Setzt Version 1.3 voraus.
--   * IDs sperren und entsperren nach geprüfter Meldung (Tabelle locked_ids, Funktionen id_sperren und id_entsperren)
-- Sperren:     select id_sperren('<target_code aus abuse_reports>', 'Grund');
-- Aufheben:    select id_entsperren('<target_code>');
begin;

-- ======================================================================
-- Version 1.4: IDs sperren
-- ======================================================================
-- Nur von Hand im SQL Editor, nach geprüfter Meldung. p_code ist target_code aus abuse_reports, nicht die sichtbare ID.
-- Gesperrt heißt: kein Empfangen, keine Schlüssel für neue Kontakte, keine Anmeldung für andere Funktionen. Löschen bleibt möglich.
-- Grenze: Umschläge tragen keinen Absender. Eine nachgebaute App könnte an Kontakte, deren Schlüssel sie schon hat, weiter senden.
CREATE TABLE IF NOT EXISTS public.locked_ids (
    id text PRIMARY KEY,
    at timestamp with time zone NOT NULL DEFAULT now(),
    note text
);

CREATE OR REPLACE FUNCTION public.id_sperren(p_code text, p_grund text) RETURNS text
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $$
begin
  if p_code is null or not exists (select 1 from public.users where id = p_code) then return 'Diese ID gibt es nicht (mehr)'; end if;
  insert into public.locked_ids (id, note) values (p_code, left(p_grund, 500)) on conflict (id) do update set note = excluded.note;
  delete from public.push_subs where user_id = p_code;
  delete from public.verify_links where owner = p_code;
  update public.abuse_reports set done = true where target_code = p_code;
  return 'gesperrt';
end $$;

CREATE OR REPLACE FUNCTION public.id_entsperren(p_code text) RETURNS text
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $$
begin
  delete from public.locked_ids where id = p_code;
  return case when found then 'entsperrt' else 'war nicht gesperrt' end;
end $$;

REVOKE ALL ON FUNCTION public.id_sperren(p_code text, p_grund text) FROM PUBLIC, anon, authenticated, service_role;
REVOKE ALL ON FUNCTION public.id_entsperren(p_code text) FROM PUBLIC, anon, authenticated, service_role;

CREATE OR REPLACE FUNCTION public.check_login(p_id text, p_token text) RETURNS void
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $$
declare h text := encode(sha256(convert_to(coalesce(p_token, ''), 'UTF8')), 'hex');
begin
  if not exists (select 1 from public.sessions where token_hash = h and user_id = p_id and expires > now())
     and not exists (select 1 from public.users where id = p_id and chain_tip is null and token_hash = h) then
    raise exception 'Anmeldung fehlgeschlagen';
  end if;
  -- Version 1.4: Eine gesperrte ID kann nur noch gelöscht werden (siehe delete_account).
  if coalesce(current_setting('om.loeschen', true), '') <> '1' and exists (select 1 from public.locked_ids l where l.id = p_id) then
    raise exception 'ID gesperrt';
  end if;
end $$;

CREATE OR REPLACE FUNCTION public.delete_account(p_id text, p_token text) RETURNS void
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $$
begin
  perform set_config('om.loeschen', '1', true);
  perform public.check_login(p_id, p_token);
  perform set_config('om.loeschen', '', true);
  perform 1 from public.inbox where box = p_id order by id for update;
  delete from public.inbox where box = p_id;
  delete from public.push_subs where user_id = p_id;
  delete from public.olm_otks where user_id = p_id;
  delete from public.olm_ids where user_id = p_id;
  delete from public.pq_keys where user_id = p_id;
  delete from public.verify_links where owner = p_id;
  delete from public.pin_vault where user_id = p_id;
  delete from public.bug_reports where user_id = p_id;
  -- Version 1.2: Eigene Meldungen über andere bleiben zur Bearbeitung, aber ohne den Melder.
  update public.abuse_reports set reporter = null where reporter = p_id;
  delete from public.helper_slots where owner = p_id;
  delete from public.put_count where box = p_id;
  delete from public.locked_ids where id = p_id;
  delete from public.claim_log where caller = p_id or target = p_id;
  delete from public.users where id = p_id;
  insert into public.deleted_ids (id) values (p_id) on conflict do nothing;
end $$;

CREATE OR REPLACE FUNCTION public.get_key(p_id text) RETURNS text
    LANGUAGE sql SECURITY DEFINER
    SET search_path TO ''
    AS $$
  select public_key from public.users u where u.id = p_id and not exists (select 1 from public.locked_ids l where l.id = p_id);
$$;

CREATE OR REPLACE FUNCTION public.inbox_put(p_box text, p_env text) RETURNS void
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $$
declare n int;
begin
  n := octet_length(p_env);
  -- Nur die vier festen Größen der App (2, 16, 128 und 512 KB, als Base64 mit Hülle).
  if n is null or n not in (2856, 21972, 174888, 699176) or p_env !~ '^[A-Za-z0-9+/]+={0,2}$' then raise exception 'Ungültiger Umschlag'; end if;
  if not exists (select 1 from public.users where id = p_box) or exists (select 1 from public.locked_ids l where l.id = p_box) then raise exception 'Unbekannter Empfänger'; end if;
  if public.gw_ok() then
    -- Version 1.2: Grenze pro Briefkasten statt ein gemeinsamer Topf für alle. Wer einen Briefkasten flutet,
    -- trifft nur diesen. Gespeichert wird nur eine Zahl pro Stunde, danach ist sie weg.
    delete from public.put_count where stunde < date_trunc('hour', now());
    insert into public.put_count as c (box, stunde, klein, gross)
      values (p_box, date_trunc('hour', now()), (n <= 21972)::int, (n > 21972)::int)
      on conflict (box, stunde) do update set klein = c.klein + excluded.klein, gross = c.gross + excluded.gross
      where c.klein + excluded.klein <= 6000 and c.gross + excluded.gross <= 1500;
    if not found then raise exception 'Zu viele Anfragen, bitte später nochmal'; end if;
  else
    perform public.rate_check('put', 300, interval '1 minute');
    if n > 21972 then perform public.rate_check('gross', 300, interval '1 hour'); end if;
  end if;
  -- Pro Briefkasten nacheinander, damit die Grenzen auch bei gleichzeitigem Einwerfen halten.
  perform pg_advisory_xact_lock(hashtextextended('box|' || p_box, 0));
  if (select count(*) from public.inbox where box = p_box) >= 500
     or (select coalesce(sum(octet_length(env)), 0) from public.inbox where box = p_box) + n > 20000000 then
    raise exception 'Der Briefkasten ist voll';
  end if;
  -- Gesamtgrenze über ALLE Briefkästen: prüft der Trigger inbox_total_add beim Einfügen
  -- (Zähler mit Zeilensperre, hält auch bei gleichzeitigem Einwerfen in verschiedene Briefkästen).
  insert into public.inbox (box, env) values (p_box, p_env);
end $$;

CREATE OR REPLACE FUNCTION public.olm_claim2(p_peer text) RETURNS jsonb
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $_$
declare r record;
begin
  perform public.rate_check('claim', 30, interval '1 hour');
  if p_peer is null or p_peer !~ '^[0-9a-f]{64}$' then raise exception 'Ungültig'; end if;
  if exists (select 1 from public.locked_ids l where l.id = p_peer) then return null; end if;
  if public.claim_budget_ok(p_peer) then
    delete from public.olm_otks where ctid = (select ctid from public.olm_otks
      where user_id = p_peer and not fallback order by created_at limit 1 for update skip locked)
      returning k, sig into r;
  end if;
  if r is null then
    select k, sig into r from public.olm_otks where user_id = p_peer and fallback;
  end if;
  if r is null then return null; end if;
  return (select jsonb_build_object('ik', ik, 'sk', sk, 'k', r.k, 's', r.sig) from public.olm_ids where user_id = p_peer);
end $_$;

CREATE OR REPLACE FUNCTION public.olm_identity(p_id text) RETURNS jsonb
    LANGUAGE sql SECURITY DEFINER
    SET search_path TO ''
    AS $$
  select jsonb_build_object('ik', ik, 'sk', sk) from public.olm_ids where user_id = p_id
    and not exists (select 1 from public.locked_ids l where l.id = p_id);
$$;

CREATE OR REPLACE FUNCTION public.pq_get(p_id text) RETURNS jsonb
    LANGUAGE sql SECURITY DEFINER
    SET search_path TO ''
    AS $$
  select jsonb_build_object('pk', pk, 'sig', sig) from public.pq_keys where user_id = p_id
    and not exists (select 1 from public.locked_ids l where l.id = p_id)
$$;

CREATE OR REPLACE FUNCTION public.purge_one(p_id text) RETURNS void
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $$
begin
  delete from public.olm_otks where user_id = p_id;
  delete from public.olm_ids where user_id = p_id;
  delete from public.push_subs where user_id = p_id;
  delete from public.pin_vault where user_id = p_id;
  delete from public.verify_links where owner = p_id;
  delete from public.pq_keys where user_id = p_id;
  delete from public.bug_reports where user_id = p_id;
  update public.abuse_reports set reporter = null where reporter = p_id;
  delete from public.helper_slots where owner = p_id;
  delete from public.put_count where box = p_id;
  delete from public.locked_ids where id = p_id;
  perform 1 from public.inbox where box = p_id order by id for update;
  delete from public.inbox where box = p_id;
  delete from public.users where id = p_id;
  insert into public.deleted_ids (id) values (p_id) on conflict do nothing;
end $$;

alter table public.locked_ids enable row level security;
revoke all on table public.locked_ids from public, anon, authenticated;
revoke all on function public.check_login(text, text), public.inbox_put(text, text), public.purge_one(text) from public, anon, authenticated;

commit;
notify pgrst, 'reload schema';
select case when to_regclass('public.locked_ids') is not null and to_regprocedure('public.id_sperren(text,text)') is not null
  and (select prosrc like '%ID gesperrt%' from pg_proc where proname = 'check_login' and pronamespace = 'public'::regnamespace)
  then 'Version 1.4 aktiv' else 'FEHLER: Update nicht übernommen' end as ergebnis;
