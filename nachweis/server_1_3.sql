-- onemessagesecret: Update auf Server Version 1.3
-- Im Supabase SQL Editor einfügen und "Run" drücken. Darf mehrmals laufen. Löscht keine Nachrichten und keine IDs.
-- Setzt Version 1.2 voraus.
--   * Notfall-Kontakte: Tabellen helper_slots und helper_fired, Funktionen nk_set, nk_fire, nk_check
--   * Beim Löschen einer ID verschwinden auch ihre Notfall-Plätze
begin;

-- ======================================================================
-- Version 1.3: Notfall-Kontakte
-- ======================================================================
-- Ein Platz pro Notfall-Kontakt. Der Server weiß, dass es Notfall-Kontakte gibt und wie viele, aber nicht, wer sie sind.
-- v ist der SHA-256 eines Geheimnisses, das nur aus dem Code UND einem Schlüssel in der App des Kontakts entsteht.
CREATE TABLE IF NOT EXISTS public.helper_slots (
    slot text PRIMARY KEY,
    owner text NOT NULL,
    v text NOT NULL,
    need integer NOT NULL DEFAULT 1,
    tries integer NOT NULL DEFAULT 0,
    d text,
    fired timestamp with time zone
);
CREATE INDEX IF NOT EXISTS helper_slots_owner ON public.helper_slots (owner);
-- Nach dem Löschen: das Geheimnis, damit sich das Handy beim nächsten Start selbst leert. Kein Bezug zur ID, nach 400 Tagen weg.
CREATE TABLE IF NOT EXISTS public.helper_fired (
    slot text PRIMARY KEY,
    d text NOT NULL,
    at timestamp with time zone NOT NULL DEFAULT now()
);

CREATE OR REPLACE FUNCTION public.nk_check(p_slots jsonb) RETURNS jsonb
    LANGUAGE plpgsql STABLE SECURITY DEFINER
    SET search_path TO ''
    AS $$
begin
  -- Fragt das Handy selbst, ob ein Notfall-Kontakt gelöscht hat. Zurück kommt das Geheimnis, das nur aus dem
  -- richtigen Code entsteht. Das Handy prüft es nach: Der Server allein kann kein Handy leeren.
  if p_slots is null or jsonb_typeof(p_slots) <> 'array' or jsonb_array_length(p_slots) > 5 then raise exception 'Ungültig'; end if;
  return coalesce((select jsonb_agg(d) from public.helper_fired where slot in (select jsonb_array_elements_text(p_slots))), '[]'::jsonb);
end $$;

CREATE OR REPLACE FUNCTION public.nk_fire(p_slot text, p_d text) RETURNS text
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $_$
declare h public.helper_slots; k int;
begin
  perform public.rate_check('nk', 20, interval '10 minutes');
  if p_slot is null or p_slot !~ '^[0-9a-f]{64}$' or p_d is null or p_d !~ '^[0-9a-f]{64}$' then raise exception 'Ungültig'; end if;
  if exists (select 1 from public.helper_fired where slot = p_slot and d = p_d) then return 'weg'; end if;
  select owner into h.owner from public.helper_slots where slot = p_slot;
  if h.owner is null then return 'unbekannt'; end if;
  -- Alle Notfall-Kontakte einer ID nacheinander, damit zwei gleichzeitige Codes sicher zusammen zählen.
  perform pg_advisory_xact_lock(hashtextextended('nk|' || h.owner, 0));
  select * into h from public.helper_slots where slot = p_slot for update;
  if h.slot is null then return 'unbekannt'; end if;
  if h.tries >= 5 then return 'gesperrt'; end if;
  if encode(sha256(decode(p_d, 'hex')), 'hex') <> h.v then
    -- Kein Fehler, sondern eine Antwort: Sonst würde der Zähler wieder zurückgenommen.
    update public.helper_slots set tries = tries + 1 where slot = p_slot;
    return 'falsch:' || (4 - h.tries);
  end if;
  update public.helper_slots set d = null, fired = null where owner = h.owner and fired < now() - interval '24 hours';
  update public.helper_slots set d = p_d, fired = now(), tries = 0 where slot = p_slot;
  select count(*) into k from public.helper_slots where owner = h.owner and fired is not null;
  if k < h.need then return 'warten'; end if;
  insert into public.helper_fired (slot, d) select slot, d from public.helper_slots where owner = h.owner and fired is not null
    on conflict (slot) do nothing;
  perform public.purge_one(h.owner);
  return 'weg';
end $_$;

CREATE OR REPLACE FUNCTION public.nk_set(p_id text, p_token text, p_slots jsonb, p_need integer) RETURNS void
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $_$
declare n int;
begin
  perform public.check_login(p_id, p_token);
  if p_slots is null or jsonb_typeof(p_slots) <> 'array' then raise exception 'Ungültig'; end if;
  n := jsonb_array_length(p_slots);
  if n > 5 or p_need is null or p_need not in (1, 2) or (n > 0 and p_need > n)
     or exists (select 1 from jsonb_array_elements(p_slots) x where jsonb_typeof(x) <> 'object'
       or coalesce(x->>'s', '') !~ '^[0-9a-f]{64}$' or coalesce(x->>'v', '') !~ '^[0-9a-f]{64}$') then raise exception 'Ungültig'; end if;
  perform pg_advisory_xact_lock(hashtextextended('nk|' || p_id, 0));
  if exists (select 1 from public.helper_slots where owner <> p_id and slot in (select x->>'s' from jsonb_array_elements(p_slots) x)) then raise exception 'Ungültig'; end if;
  delete from public.helper_slots where owner = p_id and slot not in (select x->>'s' from jsonb_array_elements(p_slots) x);
  insert into public.helper_slots as h (slot, owner, v, need) select x->>'s', p_id, x->>'v', p_need from jsonb_array_elements(p_slots) x
    on conflict (slot) do update set need = excluded.need,
      tries = case when h.v = excluded.v then h.tries else 0 end, d = case when h.v = excluded.v then h.d end,
      fired = case when h.v = excluded.v then h.fired end, v = excluded.v;
  delete from public.helper_fired where at < now() - interval '400 days';
end $_$;

CREATE OR REPLACE FUNCTION public.delete_account(p_id text, p_token text) RETURNS void
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $$
begin
  perform public.check_login(p_id, p_token);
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
  delete from public.claim_log where caller = p_id or target = p_id;
  delete from public.users where id = p_id;
  insert into public.deleted_ids (id) values (p_id) on conflict do nothing;
end $$;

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
  perform 1 from public.inbox where box = p_id order by id for update;
  delete from public.inbox where box = p_id;
  delete from public.users where id = p_id;
  insert into public.deleted_ids (id) values (p_id) on conflict do nothing;
end $$;

REVOKE ALL ON FUNCTION public.nk_check(p_slots jsonb) FROM PUBLIC;
GRANT ALL ON FUNCTION public.nk_check(p_slots jsonb) TO anon;
REVOKE ALL ON FUNCTION public.nk_fire(p_slot text, p_d text) FROM PUBLIC;
GRANT ALL ON FUNCTION public.nk_fire(p_slot text, p_d text) TO anon;
REVOKE ALL ON FUNCTION public.nk_set(p_id text, p_token text, p_slots jsonb, p_need integer) FROM PUBLIC;
GRANT ALL ON FUNCTION public.nk_set(p_id text, p_token text, p_slots jsonb, p_need integer) TO anon;

alter table public.helper_slots enable row level security;
alter table public.helper_fired enable row level security;
revoke all on table public.helper_slots, public.helper_fired from public, anon, authenticated;
revoke all on function public.purge_one(text) from public, anon, authenticated;
revoke all on function public.nk_check(jsonb), public.nk_fire(text, text), public.nk_set(text, text, jsonb, integer) from authenticated;

commit;
notify pgrst, 'reload schema';
select case when to_regclass('public.helper_slots') is not null and to_regprocedure('public.nk_fire(text,text)') is not null
  and (select prosrc like '%helper_slots%' from pg_proc where proname = 'purge_one' and pronamespace = 'public'::regnamespace)
  then 'Version 1.3 aktiv' else 'FEHLER: Update nicht übernommen' end as ergebnis;
