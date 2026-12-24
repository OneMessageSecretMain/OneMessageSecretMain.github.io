-- onemessagesecret: Update auf Server Version 1.2
-- Im Supabase SQL Editor einfügen und "Run" drücken. Darf mehrmals laufen. Löscht keine Nachrichten und keine IDs.
--   * Grenze für Umschläge gilt pro Briefkasten statt für alle zusammen
--   * Klingel-Bremse: Holt niemand die Post ab, klingelt das Handy immer seltener
--   * Nach "ID löschen" steht der Melder nicht mehr in Meldungen
begin;

create table if not exists public.put_count (
    box text not null,
    stunde timestamp with time zone not null,
    klein integer not null default 0,
    gross integer not null default 0,
    primary key (box, stunde)
);
alter table public.put_count enable row level security;
revoke all on table public.put_count from public, anon, authenticated;
alter table public.push_subs add column if not exists rings integer default 0 not null;
-- Schon früher gelöschte IDs: Melder ebenfalls entfernen.
update public.abuse_reports set reporter = null where reporter in (select id from public.deleted_ids);
delete from public.bug_reports where user_id in (select id from public.deleted_ids);

CREATE OR REPLACE FUNCTION public.inbox_put(p_box text, p_env text) RETURNS void
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $$
declare n int;
begin
  n := octet_length(p_env);
  -- Nur die vier festen Größen der App (2, 16, 128 und 512 KB, als Base64 mit Hülle).
  if n is null or n not in (2856, 21972, 174888, 699176) or p_env !~ '^[A-Za-z0-9+/]+={0,2}$' then raise exception 'Ungültiger Umschlag'; end if;
  if not exists (select 1 from public.users where id = p_box) then raise exception 'Unbekannter Empfänger'; end if;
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

CREATE OR REPLACE FUNCTION public.inbox_take(p_id text, p_token text) RETURNS TABLE(id bigint, env text)
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $$
begin
  perform public.check_login(p_id, p_token);
  -- Alte Umschläge (30 Tage) aller Briefkästen: gesperrte überspringen, der nächste Abruf erwischt sie.
  delete from public.inbox d where d.id in (select x.id from public.inbox x
    where x.created_at < now() - interval '30 days' order by x.id for update skip locked);
  update public.push_subs set rings = 0 where user_id = p_id and rings > 0; -- App ist offen: wieder normal klingeln
  return query select i.id, i.env from public.inbox i where i.box = p_id order by i.id limit 20;
end $$;

CREATE OR REPLACE FUNCTION public.push_ring(p_box text) RETURNS SETOF text
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $_$
declare bcol text; tcol text; has_mail boolean := true;
begin
  select column_name into bcol from information_schema.columns
   where table_schema = 'public' and table_name = 'inbox'
     and column_name in ('box','p_box','recipient','rcpt','code','to_box','dest','mailbox')
   order by ordinal_position limit 1;
  select column_name into tcol from information_schema.columns
   where table_schema = 'public' and table_name = 'inbox' and data_type like 'timestamp%'
   order by ordinal_position limit 1;
  if bcol is not null and tcol is not null then
    execute format('select exists(select 1 from public.inbox where %I = $1 and %I > now() - interval ''2 minutes'')', bcol, tcol)
      into has_mail using p_box;
  end if;
  if not has_mail then return; end if;
  return query update public.push_subs set last_push = now(), rings = rings + 1
    where user_id = p_box and (last_push is null or last_push < now() - case
        -- Version 1.2: Holt niemand die Post ab, klingelt es nach 30 Mal nur noch jede Minute, nach 100 Mal alle 5 Minuten. So kann niemand ein Handy dauernd klingeln lassen.
        when rings < 30 then interval '10 seconds' when rings < 100 then interval '1 minute'
        else interval '5 minutes' end)
    returning endpoint;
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
  delete from public.put_count where box = p_id;
  perform 1 from public.inbox where box = p_id order by id for update;
  delete from public.inbox where box = p_id;
  delete from public.users where id = p_id;
  insert into public.deleted_ids (id) values (p_id) on conflict do nothing;
end $$;

commit;

-- Kontrolle: muss "Version 1.2 aktiv" zeigen.
select case when to_regclass('public.put_count') is not null
  and (select prosrc like '%put_count%' from pg_proc where proname = 'inbox_put' and pronamespace = 'public'::regnamespace)
  and (select prosrc like '%rings%' from pg_proc where proname = 'push_ring' and pronamespace = 'public'::regnamespace)
  then 'Version 1.2 aktiv' else 'FEHLER: Update nicht übernommen' end as ergebnis;
