-- onemessagesecret: vollständiger Server, Version 1.2 (24.12.2026)
-- Version 1.2: Grenze pro Briefkasten statt gemeinsamer Topf, Klingel-Bremse, Meldungen ohne Melder nach dem Löschen.
-- Version 1.1 (Vermittler): Die App spricht nur noch mit Server A (Cloudflare Worker). Server A sieht die
-- IP-Adresse, aber nur verschlüsselte Bytes. Server B (Edge Function "gateway") öffnet die Anfrage und ruft
-- die Funktionen hier auf, ohne je eine echte IP-Adresse zu kennen. Neu: gw_ok(); geändert: ip_tag(), rate_check().
-- Grundlage: One Message Server-Update 16, dazu:
--   * Gesamt-Speichergrenze mit Zähler und Zeilensperre (hält auch bei gleichzeitigem Einwerfen)
--   * Anfragen ohne IP-Angabe haben eine gemeinsame Grenze statt gar keiner
--   * Zeilenschutz (RLS) auf ALLEN Tabellen, Standardrechte von Supabase zurückgenommen
--   * alte Funktionen ohne Gerätebindung entfernt (pin_setup, pin_unlock, olm_claim)
-- Enthält KEINE Daten und keine Geheimnisse. Der Push-Schlüssel (Tabelle push_config) und der
-- Tagesschlüssel für IP-Prüfwerte (Tabelle ip_salt) entstehen auf dem echten Server und liegen nur dort.
-- Die Rollen anon / authenticated / service_role sind die Standard-Rollen von Supabase:
--   anon          = jeder im Internet (die App), nur über die freigegebenen Funktionen
--   service_role  = nur die Edge Function "notify" (Benachrichtigungen)
-- Ausführen: Supabase > SQL Editor > ganze Datei einfügen > Run. Nur auf einem NEUEN, leeren Projekt.
-- Ob der echte Server genau diesen Code ausführt, zeigt kontrolle_echter_server.sql.


-- Supabase gibt neuen Tabellen, Sequenzen und Funktionen in public sonst automatisch Rechte für
-- anon und authenticated. Das wird hier VOR dem Anlegen abgeschaltet.
ALTER DEFAULT PRIVILEGES IN SCHEMA public REVOKE ALL ON TABLES FROM anon, authenticated;
ALTER DEFAULT PRIVILEGES IN SCHEMA public REVOKE ALL ON SEQUENCES FROM anon, authenticated;
ALTER DEFAULT PRIVILEGES IN SCHEMA public REVOKE ALL ON FUNCTIONS FROM anon, authenticated;
-- Postgres erlaubt sonst JEDEM (PUBLIC) neue Funktionen aufzurufen; das gilt nur für Funktionen,
-- die die Rolle postgres anlegt. Freigaben für die App stehen unten ausdrücklich.
ALTER DEFAULT PRIVILEGES REVOKE EXECUTE ON FUNCTIONS FROM PUBLIC;

SET check_function_bodies = false;

CREATE SCHEMA IF NOT EXISTS public;

-- Name: SCHEMA public; Type: COMMENT; Schema: -; Owner: -

COMMENT ON SCHEMA public IS 'standard public schema';

-- Name: chain_setup(text, text, text); Type: FUNCTION; Schema: public; Owner: -

CREATE FUNCTION public.chain_setup(p_id text, p_token text, p_tip text) RETURNS void
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $_$
begin
  perform public.check_login(p_id, p_token);
  if p_tip is null or p_tip !~ '^[0-9a-f]{64}$' then raise exception 'Ungültig'; end if;
  update public.users set chain_tip = p_tip, chain_set = now() where id = p_id;
end $_$;

-- Name: check_login(text, text); Type: FUNCTION; Schema: public; Owner: -

CREATE FUNCTION public.check_login(p_id text, p_token text) RETURNS void
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $$
declare h text := encode(sha256(convert_to(coalesce(p_token, ''), 'UTF8')), 'hex');
begin
  if exists (select 1 from public.sessions where token_hash = h and user_id = p_id and expires > now()) then return; end if;
  if exists (select 1 from public.users where id = p_id and chain_tip is null and token_hash = h) then return; end if;
  raise exception 'Anmeldung fehlgeschlagen';
end $$;

-- Name: claim_budget_ok(text); Type: FUNCTION; Schema: public; Owner: -

CREATE FUNCTION public.claim_budget_ok(p_peer text) RETURNS boolean
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $$
declare h int; d int;
begin
  perform pg_advisory_xact_lock(hashtextextended('claim|' || p_peer, 0));
  delete from public.claim_count where at < now() - interval '24 hours';
  insert into public.claim_count (target, at) values (p_peer, date_trunc('hour', now()));
  select count(*) filter (where at >= date_trunc('hour', now())), count(*)
    into h, d from public.claim_count where target = p_peer;
  return h <= 10 and d <= 30;
end $$;

-- Name: delete_account(text, text); Type: FUNCTION; Schema: public; Owner: -

CREATE FUNCTION public.delete_account(p_id text, p_token text) RETURNS void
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

-- Name: drop_sub(text); Type: FUNCTION; Schema: public; Owner: -

CREATE FUNCTION public.drop_sub(p_endpoint text) RETURNS void
    LANGUAGE sql SECURITY DEFINER
    SET search_path TO ''
    AS $$
  delete from public.push_subs where endpoint = p_endpoint;
$$;

-- Name: get_key(text); Type: FUNCTION; Schema: public; Owner: -

CREATE FUNCTION public.get_key(p_id text) RETURNS text
    LANGUAGE sql SECURITY DEFINER
    SET search_path TO ''
    AS $$
  select public_key from public.users where id = p_id;
$$;

-- Name: inbox_ack(text, text, bigint[]); Type: FUNCTION; Schema: public; Owner: -

CREATE FUNCTION public.inbox_ack(p_id text, p_token text, p_ids bigint[]) RETURNS void
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $$
begin
  perform public.check_login(p_id, p_token);
  perform 1 from public.inbox where box = p_id and id = any(p_ids) order by id for update;
  delete from public.inbox where box = p_id and id = any(p_ids);
end $$;

-- Name: inbox_put(text, text); Type: FUNCTION; Schema: public; Owner: -

CREATE FUNCTION public.inbox_put(p_box text, p_env text) RETURNS void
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

-- Name: inbox_put2(text, text, text); Type: FUNCTION; Schema: public; Owner: -

CREATE FUNCTION public.inbox_put2(p_box text, p_env text, p_pow text) RETURNS void
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $_$
declare d bytea;
begin
  if p_pow is null or length(p_pow) > 16 or p_pow !~ '^[0-9a-z]+$' then
    raise exception 'Rechenaufgabe fehlt.';
  end if;
  d := pg_catalog.sha256(convert_to(
         p_box || ':' || encode(pg_catalog.sha256(convert_to(p_env, 'UTF8')), 'hex') || ':' || p_pow, 'UTF8'));
  if get_byte(d, 0) <> 0 or get_byte(d, 1) >= 4 then
    raise exception 'Rechenaufgabe falsch gelöst.';
  end if;
  perform public.inbox_put(p_box, p_env);
end $_$;

-- Name: inbox_take(text, text); Type: FUNCTION; Schema: public; Owner: -

CREATE FUNCTION public.inbox_take(p_id text, p_token text) RETURNS TABLE(id bigint, env text)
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

-- Name: gw_ok(); Type: FUNCTION; Schema: public; Owner: -

CREATE FUNCTION public.gw_ok() RETURNS boolean
    LANGUAGE plpgsql STABLE SECURITY DEFINER
    SET search_path TO ''
    AS $$
declare h text := current_setting('request.headers', true); g text; s text;
begin
  -- Version 1.1: Kommt die Anfrage über den eigenen Eingang (Server B, Edge Function "gateway")?
  -- Nur wer das Geheimnis aus dem Tresor kennt (Supabase Vault, Name om_gateway), gilt als Eingang.
  if h is null or h = '' then return false; end if;
  g := h::json->>'x-om-gw';
  if g is null or length(g) < 32 then return false; end if;
  select decrypted_secret into s from vault.decrypted_secrets where name = 'om_gateway' limit 1;
  return s is not null and length(s) >= 32 and g = s;
exception when others then return false;
end $$;

-- Name: ip_tag(); Type: FUNCTION; Schema: public; Owner: -

CREATE FUNCTION public.ip_tag() RETURNS text
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $$
declare v_ip text; s text; t text;
begin
  -- Version 1.1: Über den Eingang kommt nie eine echte IP-Adresse an. Server A schickt höchstens einen
  -- Prüfwert, der stündlich wechselt und ohne den Schlüssel von Server A nichts verrät.
  -- Die Kopfzeilen mit Adressen (x-forwarded-for, cf-connecting-ip) werden dann gar nicht gelesen.
  if public.gw_ok() then
    t := current_setting('request.headers', true)::json->>'x-om-tag';
    if t is null or t !~ '^[0-9a-f]{32,64}$' then return 'gateway'; end if;
    v_ip := 'vermittler|' || t;
  else
    v_ip := public.req_ip();
    if v_ip = 'unbekannt' then return v_ip; end if;
  end if;
  delete from public.ip_salt where day < current_date;
  select salt into s from public.ip_salt where day = current_date;
  if s is null then
    insert into public.ip_salt (day, salt)
      values (current_date, encode(sha256(convert_to(gen_random_uuid()::text || gen_random_uuid()::text, 'UTF8')), 'hex'))
      on conflict (day) do nothing;
    select salt into s from public.ip_salt where day = current_date;
  end if;
  return encode(sha256(convert_to(s || '|' || v_ip, 'UTF8')), 'hex');
end $$;

-- Name: login(text, text); Type: FUNCTION; Schema: public; Owner: -

CREATE FUNCTION public.login(p_id text, p_otp text) RETURNS text
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $_$
declare tip text; x text; tok text; i int;
begin
  perform public.rate_check('login', 60, interval '10 minutes');
  if p_otp is null or p_otp !~ '^[0-9a-f]{64}$' then raise exception 'Anmeldung fehlgeschlagen'; end if;
  select chain_tip into tip from public.users where id = p_id for update;
  if tip is null then raise exception 'Anmeldung fehlgeschlagen'; end if;
  x := p_otp;
  for i in 1..64 loop
    x := encode(sha256(decode(x, 'hex')), 'hex');
    if x = tip then
      update public.users set chain_tip = p_otp where id = p_id;
      delete from public.sessions where user_id = p_id and expires < now();
      delete from public.sessions where token_hash in (select token_hash from public.sessions where user_id = p_id order by expires desc offset 4);
      tok := replace(gen_random_uuid()::text, '-', '') || replace(gen_random_uuid()::text, '-', '');
      insert into public.sessions (token_hash, user_id, expires)
        values (encode(sha256(convert_to(tok, 'UTF8')), 'hex'), p_id, now() + interval '12 hours');
      return tok;
    end if;
  end loop;
  raise exception 'Anmeldung fehlgeschlagen';
end $_$;

-- Name: logout(text, text); Type: FUNCTION; Schema: public; Owner: -

CREATE FUNCTION public.logout(p_id text, p_token text) RETURNS void
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $$
begin
  delete from public.sessions where user_id = p_id and token_hash = encode(sha256(convert_to(coalesce(p_token, ''), 'UTF8')), 'hex');
end $$;


-- Name: olm_claim2(text); Type: FUNCTION; Schema: public; Owner: -

CREATE FUNCTION public.olm_claim2(p_peer text) RETURNS jsonb
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $_$
declare r record;
begin
  perform public.rate_check('claim', 30, interval '1 hour');
  if p_peer is null or p_peer !~ '^[0-9a-f]{64}$' then raise exception 'Ungültig'; end if;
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

-- Name: olm_count(text, text); Type: FUNCTION; Schema: public; Owner: -

CREATE FUNCTION public.olm_count(p_id text, p_token text) RETURNS integer
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $$
begin
  perform public.check_login(p_id, p_token);
  if not exists (select 1 from public.olm_ids where user_id = p_id) then return -1; end if;
  return (select count(*) from public.olm_otks where user_id = p_id and not fallback);
end $$;

-- Name: olm_identity(text); Type: FUNCTION; Schema: public; Owner: -

CREATE FUNCTION public.olm_identity(p_id text) RETURNS jsonb
    LANGUAGE sql SECURITY DEFINER
    SET search_path TO ''
    AS $$
  select jsonb_build_object('ik', ik, 'sk', sk) from public.olm_ids where user_id = p_id;
$$;

-- Name: olm_publish(text, text, text, text, jsonb, jsonb); Type: FUNCTION; Schema: public; Owner: -

CREATE FUNCTION public.olm_publish(p_id text, p_token text, p_ik text, p_sk text, p_otks jsonb, p_fallback jsonb) RETURNS integer
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $$
declare o jsonb;
begin
  perform public.check_login(p_id, p_token);
  if octet_length(p_ik) > 100 or octet_length(p_sk) > 100 then raise exception 'Ungültig'; end if;
  insert into public.olm_ids (user_id, ik, sk) values (p_id, p_ik, p_sk) on conflict (user_id) do nothing;
  if not exists (select 1 from public.olm_ids where user_id = p_id and ik = p_ik and sk = p_sk) then
    raise exception 'Schlüssel passt nicht zu diesem Konto';
  end if;
  if jsonb_typeof(p_otks) = 'array' then
    if jsonb_array_length(p_otks) > 100 then raise exception 'Zu viele Schlüssel'; end if;
    for o in select * from jsonb_array_elements(p_otks) loop
      if octet_length(o->>'k') > 100 or octet_length(o->>'s') > 200 then raise exception 'Ungültig'; end if;
      insert into public.olm_otks (user_id, k, sig) values (p_id, o->>'k', o->>'s') on conflict do nothing;
    end loop;
  end if;
  if jsonb_typeof(p_fallback) = 'object' then
    if octet_length(p_fallback->>'k') > 100 or octet_length(p_fallback->>'s') > 200 then raise exception 'Ungültig'; end if;
    delete from public.olm_otks where user_id = p_id and fallback;
    insert into public.olm_otks (user_id, k, sig, fallback) values (p_id, p_fallback->>'k', p_fallback->>'s', true)
      on conflict (user_id, k) do update set fallback = true;
  end if;
  -- Höchstens 100 Einmal-Schlüssel behalten, die ältesten fliegen raus.
  delete from public.olm_otks where user_id = p_id and not fallback and k not in
    (select k from public.olm_otks where user_id = p_id and not fallback order by created_at desc limit 100);
  return (select count(*) from public.olm_otks where user_id = p_id and not fallback);
end $$;

-- Name: pin_clear(text, text); Type: FUNCTION; Schema: public; Owner: -

CREATE FUNCTION public.pin_clear(p_id text, p_token text) RETURNS void
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $$
begin
  perform public.check_login(p_id, p_token);
  delete from public.pin_vault where user_id = p_id;
end $$;


-- Name: pin_setup2(text, text, text, text, text); Type: FUNCTION; Schema: public; Owner: -

CREATE FUNCTION public.pin_setup2(p_id text, p_token text, p_verifier text, p_secret text, p_device text) RETURNS void
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $$
begin
  perform public.check_login(p_id, p_token);
  if length(p_verifier) > 100 or length(p_secret) > 100 or p_device is null or length(p_device) < 32 or length(p_device) > 100 then raise exception 'Ungültig'; end if;
  insert into public.pin_vault (user_id, verifier, secret, device_hash)
    values (p_id, encode(sha256(convert_to(p_verifier, 'UTF8')), 'hex'), p_secret, encode(sha256(convert_to(p_device, 'UTF8')), 'hex'))
  on conflict (user_id) do update set verifier = excluded.verifier, secret = excluded.secret, device_hash = excluded.device_hash, tries = 0, updated_at = now();
end $$;


-- Name: pin_unlock2(text, text, text); Type: FUNCTION; Schema: public; Owner: -

CREATE FUNCTION public.pin_unlock2(p_id text, p_device text, p_verifier text) RETURNS text
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $$
declare r record;
begin
  perform public.rate_check('pin', 30, interval '10 minutes');
  select * into r from public.pin_vault where user_id = p_id for update;
  if r is null or r.device_hash is null or r.device_hash <> encode(sha256(convert_to(coalesce(p_device, ''), 'UTF8')), 'hex') then return null; end if;
  if r.verifier = encode(sha256(convert_to(p_verifier, 'UTF8')), 'hex') then
    update public.pin_vault set tries = 0 where user_id = p_id;
    return r.secret;
  end if;
  if r.tries + 1 >= 10 then delete from public.pin_vault where user_id = p_id;
  else update public.pin_vault set tries = r.tries + 1 where user_id = p_id; end if;
  return null;
end $$;

-- Name: pq_get(text); Type: FUNCTION; Schema: public; Owner: -

CREATE FUNCTION public.pq_get(p_id text) RETURNS jsonb
    LANGUAGE sql SECURITY DEFINER
    SET search_path TO ''
    AS $$
  select jsonb_build_object('pk', pk, 'sig', sig) from public.pq_keys where user_id = p_id
$$;

-- Name: pq_publish(text, text, text, text); Type: FUNCTION; Schema: public; Owner: -

CREATE FUNCTION public.pq_publish(p_id text, p_token text, p_pk text, p_sig text) RETURNS void
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $$
begin
  perform public.check_login(p_id, p_token);
  if octet_length(p_pk) > 2000 or octet_length(p_sig) > 200 then raise exception 'Ungültig'; end if;
  if exists (select 1 from public.pq_keys where user_id = p_id and updated_at > now() - interval '1 hour') then
    raise exception 'Quanten-Schlüssel höchstens einmal pro Stunde ändern.';
  end if;
  insert into public.pq_keys (user_id, pk, sig) values (p_id, p_pk, p_sig)
  on conflict (user_id) do update set pk = excluded.pk, sig = excluded.sig, updated_at = now();
end $$;

-- Name: purge_idle(); Type: FUNCTION; Schema: public; Owner: -

CREATE FUNCTION public.purge_idle() RETURNS integer
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $$
declare r record; n int := 0;
begin
  for r in select id from public.users
           where idle_days is not null and last_seen is not null
             and last_seen < current_date - idle_days
           limit 50
  loop
    begin
      perform public.purge_one(r.id);
      n := n + 1;
    exception when others then
      raise warning 'purge_one % ging nicht: %', r.id, sqlerrm;
    end;
  end loop;
  return n;
end $$;

-- Name: purge_one(text); Type: FUNCTION; Schema: public; Owner: -

CREATE FUNCTION public.purge_one(p_id text) RETURNS void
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

-- Name: push_ring(text); Type: FUNCTION; Schema: public; Owner: -

CREATE FUNCTION public.push_ring(p_box text) RETURNS SETOF text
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

-- Name: push_test(text, text); Type: FUNCTION; Schema: public; Owner: -

CREATE FUNCTION public.push_test(p_id text, p_token text) RETURNS jsonb
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $$
declare eps text[];
begin
  perform public.check_login(p_id, p_token);
  if exists (select 1 from public.push_subs where user_id = p_id and last_push > now() - interval '30 seconds') then
    return jsonb_build_object('wait', true, 'endpoints', '[]'::jsonb);
  end if;
  with u as (update public.push_subs set last_push = now() where user_id = p_id returning endpoint)
  select coalesce(array_agg(endpoint), '{}') into eps from u;
  return jsonb_build_object('wait', false, 'endpoints', to_jsonb(eps));
end $$;

-- Name: rate_check(text, integer, interval); Type: FUNCTION; Schema: public; Owner: -

CREATE FUNCTION public.rate_check(p_kind text, p_max integer, p_window interval) RETURNS void
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $$
declare v_tag text := public.ip_tag();
begin
  -- Ohne IP-Angabe teilen sich alle solchen Anfragen EINEN Topf mit 10-facher Grenze, statt gar keiner
  -- Grenze. (Supabase liefert normal immer eine Adresse.) Gespeichert wird nur ein fester Prüfwert.
  if v_tag = 'unbekannt' then
    v_tag := encode(sha256(convert_to('onemessage-ohne-ip', 'UTF8')), 'hex');
    p_max := p_max * 10;
  end if;
  -- Version 1.1: Anfragen über den Eingang ohne Prüfwert (Umschläge abgeben) teilen sich einen Topf mit
  -- 20-facher Grenze. So kann der Server Umschläge nicht nach Absender gruppieren. Schutz dort:
  -- Rechenaufgabe pro Umschlag, Speichergrenzen, und Server A begrenzt pro Adresse.
  if v_tag = 'gateway' then
    v_tag := encode(sha256(convert_to('onemessage-vermittler', 'UTF8')), 'hex');
    p_max := p_max * 20;
  end if;
  -- Gleichzeitige Anfragen derselben Adresse nacheinander zählen, sonst rutschen viele auf einmal durch.
  perform pg_advisory_xact_lock(hashtextextended('rate|' || p_kind || '|' || v_tag, 0));
  delete from public.rate_log where at < now() - interval '1 hour';
  if (select count(*) from public.rate_log where ip_hash = v_tag and kind = p_kind and at > now() - p_window) >= p_max then
    raise exception 'Zu viele Anfragen, bitte später nochmal';
  end if;
  insert into public.rate_log (ip_hash, kind) values (v_tag, p_kind);
end $$;

-- Name: register(text, text, text); Type: FUNCTION; Schema: public; Owner: -

CREATE FUNCTION public.register(p_id text, p_key text, p_token text) RETURNS void
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $$
begin
  if p_id is null or p_id !~ '^[0-9a-f]{64}$' or p_key is null or octet_length(p_key) > 200 then raise exception 'Ungültig'; end if;
  perform public.rate_check('register', 5, interval '1 hour');
  if exists (select 1 from public.deleted_ids where id = p_id) then raise exception 'Diese ID ist gesperrt'; end if;
  insert into public.users values (p_id, p_key, encode(sha256(convert_to(p_token, 'UTF8')), 'hex'));
end $$;

-- Name: remove_sub(text, text, text); Type: FUNCTION; Schema: public; Owner: -

CREATE FUNCTION public.remove_sub(p_id text, p_token text, p_endpoint text) RETURNS void
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $$
begin
  perform public.check_login(p_id, p_token);
  delete from public.push_subs where endpoint = p_endpoint and user_id = p_id;
end $$;

-- Name: report_bug(text, text, text, text); Type: FUNCTION; Schema: public; Owner: -

CREATE FUNCTION public.report_bug(p_id text, p_token text, p_text text, p_info text) RETURNS void
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $$
begin
  perform public.check_login(p_id, p_token);
  if length(p_text) > 2500 or length(p_info) > 1000 then raise exception 'Die Meldung ist zu lang.'; end if;
  if (select count(*) from public.bug_reports where user_id = p_id and created_at > now() - interval '1 day') >= 5 then
    raise exception 'Höchstens 5 Meldungen pro Tag';
  end if;
  insert into public.bug_reports (user_id, report, info) values (p_id, p_text, p_info);
end $$;

-- Name: report_user(text, text, text, text, text, text, text); Type: FUNCTION; Schema: public; Owner: -

CREATE FUNCTION public.report_user(p_id text, p_token text, p_target text, p_target_id text, p_reason text, p_text text, p_evidence text) RETURNS void
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $$
begin
  perform public.check_login(p_id, p_token);
  if length(p_target) > 64 or length(p_target_id) > 20 or length(p_reason) > 200 or length(p_text) > 2500 or length(p_evidence) > 10000 then raise exception 'Die Meldung ist zu lang.'; end if;
  if p_target = p_id then raise exception 'Du kannst dich nicht selbst melden.'; end if;
  if (select count(*) from public.abuse_reports
      where reporter = p_id and created_at > now() - interval '1 day') >= 10 then
    raise exception 'Zu viele Meldungen heute. Bitte morgen wieder.';
  end if;
  insert into public.abuse_reports (reporter, target_code, target_id, reason, details, evidence)
  values (p_id, p_target, nullif(p_target_id, ''), p_reason, nullif(p_text, ''), nullif(p_evidence, ''));
end $$;

-- Name: req_ip(); Type: FUNCTION; Schema: public; Owner: -

CREATE FUNCTION public.req_ip() RETURNS text
    LANGUAGE sql STABLE
    SET search_path TO ''
    AS $$
  select coalesce(
    nullif(current_setting('request.headers', true)::json->>'cf-connecting-ip', ''),
    nullif(split_part(current_setting('request.headers', true)::json->>'x-forwarded-for', ',', 1), ''),
    'unbekannt');
$$;

-- Name: save_sub(text, text, text); Type: FUNCTION; Schema: public; Owner: -

CREATE FUNCTION public.save_sub(p_id text, p_token text, p_endpoint text) RETURNS void
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $$
begin
  perform public.check_login(p_id, p_token);
  if p_endpoint is null or p_endpoint !~ '^https://' or octet_length(p_endpoint) > 1000 then raise exception 'Ungültig'; end if;
  insert into public.push_subs (endpoint, user_id) values (p_endpoint, p_id)
  on conflict (endpoint) do update set created_at = now() where public.push_subs.user_id = p_id;
  delete from public.push_subs where user_id = p_id and endpoint not in
    (select endpoint from public.push_subs where user_id = p_id order by created_at desc limit 5);
end $$;

-- Name: touch(text, text, integer); Type: FUNCTION; Schema: public; Owner: -

CREATE FUNCTION public.touch(p_id text, p_token text, p_days integer) RETURNS void
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $$
begin
  perform public.check_login(p_id, p_token);
  update public.users set last_seen = current_date,
    idle_days = case when p_days in (7, 30, 90, 180) then p_days else null end
  where id = p_id;
  perform public.purge_idle();
end $$;

-- Name: users_cleanup(); Type: FUNCTION; Schema: public; Owner: -

CREATE FUNCTION public.users_cleanup() RETURNS trigger
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $$
begin
  delete from public.pq_keys where user_id = old.id;
  delete from public.verify_links where owner = old.id;
  return old;
end $$;

-- Name: vapid(text, jsonb); Type: FUNCTION; Schema: public; Owner: -

CREATE FUNCTION public.vapid(p_public text, p_private jsonb) RETURNS jsonb
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $$
begin
  if p_public is not null then
    insert into public.push_config (public_key, private_key) values (p_public, p_private) on conflict do nothing;
  end if;
  return (select jsonb_build_object('public', public_key, 'private', private_key) from public.push_config);
end $$;

-- Name: verify_cancel(text, text, text); Type: FUNCTION; Schema: public; Owner: -

CREATE FUNCTION public.verify_cancel(p_id text, p_token text, p_tok text) RETURNS void
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $$
begin
  perform public.check_login(p_id, p_token);
  delete from public.verify_links where tok = p_tok and owner = p_id;
end $$;

-- Name: verify_put(text, text, text, text, integer); Type: FUNCTION; Schema: public; Owner: -

CREATE FUNCTION public.verify_put(p_id text, p_token text, p_tok text, p_box text, p_hours integer) RETURNS void
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $$
begin
  perform public.check_login(p_id, p_token);
  if p_tok is null or octet_length(p_tok) > 64 or p_box is null or octet_length(p_box) > 2000 then raise exception 'Ungültig'; end if;
  delete from public.verify_links where expires_at < now();
  if (select count(*) from public.verify_links
      where owner = p_id and created_at > now() - interval '1 day') >= 20 then
    raise exception 'Zu viele offene Prüf-Links. Bitte morgen wieder.';
  end if;
  insert into public.verify_links (tok, box, owner, expires_at)
  values (p_tok, p_box, p_id, now() + make_interval(hours => greatest(1, least(coalesce(p_hours, 24), 168))));
end $$;

-- Name: verify_take(text); Type: FUNCTION; Schema: public; Owner: -

CREATE FUNCTION public.verify_take(p_tok text) RETURNS text
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $$
declare b text;
begin
  delete from public.verify_links where tok = p_tok and expires_at > now() returning box into b;
  return b;
end $$;

-- Name: abuse_reports; Type: TABLE; Schema: public; Owner: -

CREATE TABLE public.abuse_reports (
    id bigint NOT NULL,
    created_at timestamp with time zone DEFAULT now(),
    reporter text,
    target_code text,
    target_id text,
    reason text,
    details text,
    evidence text,
    done boolean DEFAULT false
);

-- Name: abuse_reports_id_seq; Type: SEQUENCE; Schema: public; Owner: -

CREATE SEQUENCE public.abuse_reports_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;

-- Name: abuse_reports_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -

ALTER SEQUENCE public.abuse_reports_id_seq OWNED BY public.abuse_reports.id;

-- Name: bug_reports; Type: TABLE; Schema: public; Owner: -

CREATE TABLE public.bug_reports (
    id bigint NOT NULL,
    user_id text,
    report text,
    info text,
    created_at timestamp with time zone DEFAULT now()
);

-- Name: bug_reports_id_seq; Type: SEQUENCE; Schema: public; Owner: -

CREATE SEQUENCE public.bug_reports_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;

-- Name: bug_reports_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -

ALTER SEQUENCE public.bug_reports_id_seq OWNED BY public.bug_reports.id;

-- Name: claim_count; Type: TABLE; Schema: public; Owner: -

CREATE TABLE public.claim_count (
    target text NOT NULL,
    at timestamp with time zone DEFAULT now() NOT NULL
);

-- Name: claim_log; Type: TABLE; Schema: public; Owner: -

CREATE TABLE public.claim_log (
    caller text,
    target text,
    at timestamp with time zone DEFAULT now()
);

-- Name: deleted_ids; Type: TABLE; Schema: public; Owner: -

CREATE TABLE public.deleted_ids (
    id text NOT NULL,
    at timestamp with time zone DEFAULT now()
);

-- Name: inbox; Type: TABLE; Schema: public; Owner: -

CREATE TABLE public.inbox (
    id bigint NOT NULL,
    box text,
    env text,
    created_at timestamp with time zone DEFAULT now()
);

-- Name: inbox_id_seq; Type: SEQUENCE; Schema: public; Owner: -

CREATE SEQUENCE public.inbox_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;

-- Name: inbox_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -

ALTER SEQUENCE public.inbox_id_seq OWNED BY public.inbox.id;

-- Name: ip_salt; Type: TABLE; Schema: public; Owner: -

CREATE TABLE public.ip_salt (
    day date NOT NULL,
    salt text NOT NULL
);

-- Name: olm_ids; Type: TABLE; Schema: public; Owner: -

CREATE TABLE public.olm_ids (
    user_id text NOT NULL,
    ik text,
    sk text,
    created_at timestamp with time zone DEFAULT now()
);

-- Name: olm_otks; Type: TABLE; Schema: public; Owner: -

CREATE TABLE public.olm_otks (
    user_id text,
    k text,
    sig text,
    fallback boolean DEFAULT false,
    created_at timestamp with time zone DEFAULT now()
);

-- Name: pin_vault; Type: TABLE; Schema: public; Owner: -

CREATE TABLE public.pin_vault (
    user_id text NOT NULL,
    verifier text,
    secret text,
    tries integer DEFAULT 0,
    updated_at timestamp with time zone DEFAULT now(),
    device_hash text
);

-- Name: pq_keys; Type: TABLE; Schema: public; Owner: -

CREATE TABLE public.pq_keys (
    user_id text NOT NULL,
    pk text,
    sig text,
    updated_at timestamp with time zone DEFAULT now()
);

-- Name: push_config; Type: TABLE; Schema: public; Owner: -

CREATE TABLE public.push_config (
    one boolean DEFAULT true NOT NULL,
    public_key text,
    private_key jsonb
);

-- Name: push_subs; Type: TABLE; Schema: public; Owner: -

CREATE TABLE public.push_subs (
    endpoint text NOT NULL,
    user_id text,
    created_at timestamp with time zone DEFAULT now(),
    last_push timestamp with time zone,
    rings integer DEFAULT 0 NOT NULL
);

-- Name: rate_log; Type: TABLE; Schema: public; Owner: -

CREATE TABLE public.rate_log (
    ip_hash text,
    kind text,
    at timestamp with time zone DEFAULT now()
);

-- Name: sessions; Type: TABLE; Schema: public; Owner: -

CREATE TABLE public.sessions (
    token_hash text NOT NULL,
    user_id text NOT NULL,
    expires timestamp with time zone NOT NULL
);

-- Name: users; Type: TABLE; Schema: public; Owner: -

CREATE TABLE public.users (
    id text NOT NULL,
    public_key text,
    token_hash text,
    last_seen date,
    idle_days integer,
    chain_tip text,
    chain_set timestamp with time zone
);

-- Name: verify_links; Type: TABLE; Schema: public; Owner: -

CREATE TABLE public.verify_links (
    tok text NOT NULL,
    box text,
    owner text,
    created_at timestamp with time zone DEFAULT now(),
    expires_at timestamp with time zone
);

-- Name: abuse_reports id; Type: DEFAULT; Schema: public; Owner: -

ALTER TABLE ONLY public.abuse_reports ALTER COLUMN id SET DEFAULT nextval('public.abuse_reports_id_seq'::regclass);

-- Name: bug_reports id; Type: DEFAULT; Schema: public; Owner: -

ALTER TABLE ONLY public.bug_reports ALTER COLUMN id SET DEFAULT nextval('public.bug_reports_id_seq'::regclass);

-- Name: inbox id; Type: DEFAULT; Schema: public; Owner: -

ALTER TABLE ONLY public.inbox ALTER COLUMN id SET DEFAULT nextval('public.inbox_id_seq'::regclass);

-- Name: abuse_reports abuse_reports_pkey; Type: CONSTRAINT; Schema: public; Owner: -

ALTER TABLE ONLY public.abuse_reports
    ADD CONSTRAINT abuse_reports_pkey PRIMARY KEY (id);

-- Name: bug_reports bug_reports_pkey; Type: CONSTRAINT; Schema: public; Owner: -

ALTER TABLE ONLY public.bug_reports
    ADD CONSTRAINT bug_reports_pkey PRIMARY KEY (id);

-- Name: deleted_ids deleted_ids_pkey; Type: CONSTRAINT; Schema: public; Owner: -

ALTER TABLE ONLY public.deleted_ids
    ADD CONSTRAINT deleted_ids_pkey PRIMARY KEY (id);

-- Name: inbox inbox_pkey; Type: CONSTRAINT; Schema: public; Owner: -

ALTER TABLE ONLY public.inbox
    ADD CONSTRAINT inbox_pkey PRIMARY KEY (id);

-- Name: ip_salt ip_salt_pkey; Type: CONSTRAINT; Schema: public; Owner: -

ALTER TABLE ONLY public.ip_salt
    ADD CONSTRAINT ip_salt_pkey PRIMARY KEY (day);

-- Name: olm_ids olm_ids_pkey; Type: CONSTRAINT; Schema: public; Owner: -

ALTER TABLE ONLY public.olm_ids
    ADD CONSTRAINT olm_ids_pkey PRIMARY KEY (user_id);

-- Name: olm_otks olm_otks_user_id_k_key; Type: CONSTRAINT; Schema: public; Owner: -

ALTER TABLE ONLY public.olm_otks
    ADD CONSTRAINT olm_otks_user_id_k_key UNIQUE (user_id, k);

-- Name: pin_vault pin_vault_pkey; Type: CONSTRAINT; Schema: public; Owner: -

ALTER TABLE ONLY public.pin_vault
    ADD CONSTRAINT pin_vault_pkey PRIMARY KEY (user_id);

-- Name: pq_keys pq_keys_pkey; Type: CONSTRAINT; Schema: public; Owner: -

ALTER TABLE ONLY public.pq_keys
    ADD CONSTRAINT pq_keys_pkey PRIMARY KEY (user_id);

-- Name: push_config push_config_pkey; Type: CONSTRAINT; Schema: public; Owner: -

ALTER TABLE ONLY public.push_config
    ADD CONSTRAINT push_config_pkey PRIMARY KEY (one);

-- Name: push_subs push_subs_pkey; Type: CONSTRAINT; Schema: public; Owner: -

ALTER TABLE ONLY public.push_subs
    ADD CONSTRAINT push_subs_pkey PRIMARY KEY (endpoint);

-- Name: sessions sessions_pkey; Type: CONSTRAINT; Schema: public; Owner: -

ALTER TABLE ONLY public.sessions
    ADD CONSTRAINT sessions_pkey PRIMARY KEY (token_hash);

-- Name: users users_pkey; Type: CONSTRAINT; Schema: public; Owner: -

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_pkey PRIMARY KEY (id);

-- Name: verify_links verify_links_pkey; Type: CONSTRAINT; Schema: public; Owner: -

ALTER TABLE ONLY public.verify_links
    ADD CONSTRAINT verify_links_pkey PRIMARY KEY (tok);

-- Name: claim_count_target; Type: INDEX; Schema: public; Owner: -

CREATE INDEX claim_count_target ON public.claim_count USING btree (target, at);

-- Name: sessions_user; Type: INDEX; Schema: public; Owner: -

CREATE INDEX sessions_user ON public.sessions USING btree (user_id);

-- Name: users users_cleanup; Type: TRIGGER; Schema: public; Owner: -

CREATE TRIGGER users_cleanup AFTER DELETE ON public.users FOR EACH ROW EXECUTE FUNCTION public.users_cleanup();

-- Name: sessions sessions_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -

ALTER TABLE ONLY public.sessions
    ADD CONSTRAINT sessions_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE;

-- Name: claim_count; Type: ROW SECURITY; Schema: public; Owner: -


-- Name: ip_salt; Type: ROW SECURITY; Schema: public; Owner: -


-- Name: sessions; Type: ROW SECURITY; Schema: public; Owner: -


-- Name: FUNCTION chain_setup(p_id text, p_token text, p_tip text); Type: ACL; Schema: public; Owner: -

REVOKE ALL ON FUNCTION public.chain_setup(p_id text, p_token text, p_tip text) FROM PUBLIC;
GRANT ALL ON FUNCTION public.chain_setup(p_id text, p_token text, p_tip text) TO anon;
GRANT ALL ON FUNCTION public.chain_setup(p_id text, p_token text, p_tip text) TO authenticated;

-- Name: FUNCTION check_login(p_id text, p_token text); Type: ACL; Schema: public; Owner: -

REVOKE ALL ON FUNCTION public.check_login(p_id text, p_token text) FROM PUBLIC;

-- Name: FUNCTION claim_budget_ok(p_peer text); Type: ACL; Schema: public; Owner: -

REVOKE ALL ON FUNCTION public.claim_budget_ok(p_peer text) FROM PUBLIC;

-- Name: FUNCTION delete_account(p_id text, p_token text); Type: ACL; Schema: public; Owner: -

GRANT ALL ON FUNCTION public.delete_account(p_id text, p_token text) TO anon;

-- Name: FUNCTION drop_sub(p_endpoint text); Type: ACL; Schema: public; Owner: -

REVOKE ALL ON FUNCTION public.drop_sub(p_endpoint text) FROM PUBLIC;
GRANT ALL ON FUNCTION public.drop_sub(p_endpoint text) TO service_role;

-- Name: FUNCTION get_key(p_id text); Type: ACL; Schema: public; Owner: -

GRANT ALL ON FUNCTION public.get_key(p_id text) TO anon;

-- Name: FUNCTION inbox_ack(p_id text, p_token text, p_ids bigint[]); Type: ACL; Schema: public; Owner: -

GRANT ALL ON FUNCTION public.inbox_ack(p_id text, p_token text, p_ids bigint[]) TO anon;

-- Name: FUNCTION inbox_put(p_box text, p_env text); Type: ACL; Schema: public; Owner: -

REVOKE ALL ON FUNCTION public.inbox_put(p_box text, p_env text) FROM PUBLIC;

-- Name: FUNCTION inbox_put2(p_box text, p_env text, p_pow text); Type: ACL; Schema: public; Owner: -

GRANT ALL ON FUNCTION public.inbox_put2(p_box text, p_env text, p_pow text) TO anon;

-- Name: FUNCTION inbox_take(p_id text, p_token text); Type: ACL; Schema: public; Owner: -

GRANT ALL ON FUNCTION public.inbox_take(p_id text, p_token text) TO anon;

-- Name: FUNCTION gw_ok(); Type: ACL; Schema: public; Owner: -

REVOKE ALL ON FUNCTION public.gw_ok() FROM PUBLIC;
REVOKE ALL ON FUNCTION public.gw_ok() FROM anon, authenticated;

-- Name: FUNCTION ip_tag(); Type: ACL; Schema: public; Owner: -

REVOKE ALL ON FUNCTION public.ip_tag() FROM PUBLIC;

-- Name: FUNCTION login(p_id text, p_otp text); Type: ACL; Schema: public; Owner: -

REVOKE ALL ON FUNCTION public.login(p_id text, p_otp text) FROM PUBLIC;
GRANT ALL ON FUNCTION public.login(p_id text, p_otp text) TO anon;
GRANT ALL ON FUNCTION public.login(p_id text, p_otp text) TO authenticated;

-- Name: FUNCTION logout(p_id text, p_token text); Type: ACL; Schema: public; Owner: -

REVOKE ALL ON FUNCTION public.logout(p_id text, p_token text) FROM PUBLIC;
GRANT ALL ON FUNCTION public.logout(p_id text, p_token text) TO anon;
GRANT ALL ON FUNCTION public.logout(p_id text, p_token text) TO authenticated;



-- Name: FUNCTION olm_claim2(p_peer text); Type: ACL; Schema: public; Owner: -

REVOKE ALL ON FUNCTION public.olm_claim2(p_peer text) FROM PUBLIC;
GRANT ALL ON FUNCTION public.olm_claim2(p_peer text) TO anon;
GRANT ALL ON FUNCTION public.olm_claim2(p_peer text) TO authenticated;

-- Name: FUNCTION olm_count(p_id text, p_token text); Type: ACL; Schema: public; Owner: -

GRANT ALL ON FUNCTION public.olm_count(p_id text, p_token text) TO anon;

-- Name: FUNCTION olm_identity(p_id text); Type: ACL; Schema: public; Owner: -

GRANT ALL ON FUNCTION public.olm_identity(p_id text) TO anon;

-- Name: FUNCTION olm_publish(p_id text, p_token text, p_ik text, p_sk text, p_otks jsonb, p_fallback jsonb); Type: ACL; Schema: public; Owner: -

GRANT ALL ON FUNCTION public.olm_publish(p_id text, p_token text, p_ik text, p_sk text, p_otks jsonb, p_fallback jsonb) TO anon;

-- Name: FUNCTION pin_clear(p_id text, p_token text); Type: ACL; Schema: public; Owner: -

GRANT ALL ON FUNCTION public.pin_clear(p_id text, p_token text) TO anon;



-- Name: FUNCTION pin_setup2(p_id text, p_token text, p_verifier text, p_secret text, p_device text); Type: ACL; Schema: public; Owner: -

REVOKE ALL ON FUNCTION public.pin_setup2(p_id text, p_token text, p_verifier text, p_secret text, p_device text) FROM PUBLIC;
GRANT ALL ON FUNCTION public.pin_setup2(p_id text, p_token text, p_verifier text, p_secret text, p_device text) TO anon;
GRANT ALL ON FUNCTION public.pin_setup2(p_id text, p_token text, p_verifier text, p_secret text, p_device text) TO authenticated;



-- Name: FUNCTION pin_unlock2(p_id text, p_device text, p_verifier text); Type: ACL; Schema: public; Owner: -

REVOKE ALL ON FUNCTION public.pin_unlock2(p_id text, p_device text, p_verifier text) FROM PUBLIC;
GRANT ALL ON FUNCTION public.pin_unlock2(p_id text, p_device text, p_verifier text) TO anon;
GRANT ALL ON FUNCTION public.pin_unlock2(p_id text, p_device text, p_verifier text) TO authenticated;

-- Name: FUNCTION pq_get(p_id text); Type: ACL; Schema: public; Owner: -

GRANT ALL ON FUNCTION public.pq_get(p_id text) TO anon;

-- Name: FUNCTION pq_publish(p_id text, p_token text, p_pk text, p_sig text); Type: ACL; Schema: public; Owner: -

GRANT ALL ON FUNCTION public.pq_publish(p_id text, p_token text, p_pk text, p_sig text) TO anon;

-- Name: FUNCTION purge_idle(); Type: ACL; Schema: public; Owner: -

REVOKE ALL ON FUNCTION public.purge_idle() FROM PUBLIC;

-- Name: FUNCTION purge_one(p_id text); Type: ACL; Schema: public; Owner: -

REVOKE ALL ON FUNCTION public.purge_one(p_id text) FROM PUBLIC;

-- Name: FUNCTION push_ring(p_box text); Type: ACL; Schema: public; Owner: -

REVOKE ALL ON FUNCTION public.push_ring(p_box text) FROM PUBLIC;
GRANT ALL ON FUNCTION public.push_ring(p_box text) TO service_role;

-- Name: FUNCTION push_test(p_id text, p_token text); Type: ACL; Schema: public; Owner: -

REVOKE ALL ON FUNCTION public.push_test(p_id text, p_token text) FROM PUBLIC;
GRANT ALL ON FUNCTION public.push_test(p_id text, p_token text) TO service_role;

-- Name: FUNCTION rate_check(p_kind text, p_max integer, p_window interval); Type: ACL; Schema: public; Owner: -

REVOKE ALL ON FUNCTION public.rate_check(p_kind text, p_max integer, p_window interval) FROM PUBLIC;

-- Name: FUNCTION register(p_id text, p_key text, p_token text); Type: ACL; Schema: public; Owner: -

GRANT ALL ON FUNCTION public.register(p_id text, p_key text, p_token text) TO anon;

-- Name: FUNCTION remove_sub(p_id text, p_token text, p_endpoint text); Type: ACL; Schema: public; Owner: -

GRANT ALL ON FUNCTION public.remove_sub(p_id text, p_token text, p_endpoint text) TO anon;

-- Name: FUNCTION report_bug(p_id text, p_token text, p_text text, p_info text); Type: ACL; Schema: public; Owner: -

GRANT ALL ON FUNCTION public.report_bug(p_id text, p_token text, p_text text, p_info text) TO anon;

-- Name: FUNCTION report_user(p_id text, p_token text, p_target text, p_target_id text, p_reason text, p_text text, p_evidence text); Type: ACL; Schema: public; Owner: -

GRANT ALL ON FUNCTION public.report_user(p_id text, p_token text, p_target text, p_target_id text, p_reason text, p_text text, p_evidence text) TO anon;

-- Name: FUNCTION req_ip(); Type: ACL; Schema: public; Owner: -

REVOKE ALL ON FUNCTION public.req_ip() FROM PUBLIC;

-- Name: FUNCTION save_sub(p_id text, p_token text, p_endpoint text); Type: ACL; Schema: public; Owner: -

GRANT ALL ON FUNCTION public.save_sub(p_id text, p_token text, p_endpoint text) TO anon;

-- Name: FUNCTION touch(p_id text, p_token text, p_days integer); Type: ACL; Schema: public; Owner: -

GRANT ALL ON FUNCTION public.touch(p_id text, p_token text, p_days integer) TO anon;

-- Name: FUNCTION users_cleanup(); Type: ACL; Schema: public; Owner: -

REVOKE ALL ON FUNCTION public.users_cleanup() FROM PUBLIC;

-- Name: FUNCTION vapid(p_public text, p_private jsonb); Type: ACL; Schema: public; Owner: -

REVOKE ALL ON FUNCTION public.vapid(p_public text, p_private jsonb) FROM PUBLIC;
GRANT ALL ON FUNCTION public.vapid(p_public text, p_private jsonb) TO service_role;

-- Name: FUNCTION verify_cancel(p_id text, p_token text, p_tok text); Type: ACL; Schema: public; Owner: -

GRANT ALL ON FUNCTION public.verify_cancel(p_id text, p_token text, p_tok text) TO anon;

-- Name: FUNCTION verify_put(p_id text, p_token text, p_tok text, p_box text, p_hours integer); Type: ACL; Schema: public; Owner: -

GRANT ALL ON FUNCTION public.verify_put(p_id text, p_token text, p_tok text, p_box text, p_hours integer) TO anon;

-- Name: FUNCTION verify_take(p_tok text); Type: ACL; Schema: public; Owner: -

GRANT ALL ON FUNCTION public.verify_take(p_tok text) TO anon;


-- ======================================================================
-- Version 1: Zähler für die Gesamt-Speichergrenze
-- ======================================================================
CREATE TABLE public.inbox_total (
    id integer PRIMARY KEY CHECK (id = 1),
    bytes bigint NOT NULL DEFAULT 0 CHECK (bytes >= 0)
);
INSERT INTO public.inbox_total (id, bytes)
  SELECT 1, coalesce(sum(octet_length(env)), 0) FROM public.inbox ON CONFLICT (id) DO NOTHING;

-- Beim Einwerfen: erst den Zähler erhöhen. Die Zeilensperre sorgt dafür, dass gleichzeitige
-- Einwürfe nacheinander geprüft werden. Ab 200 MB nur noch kleine Umschläge (Text), höchstens 300 MB.
CREATE FUNCTION public.inbox_total_add() RETURNS trigger
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $$
declare n bigint := coalesce(octet_length(new.env), 0);
begin
  update public.inbox_total set bytes = bytes + n
   where id = 1 and bytes + n <= case when n > 21972 then 200000000 else 300000000 end;
  if not found then raise exception 'Der Server ist gerade voll'; end if;
  return new;
end $$;

CREATE FUNCTION public.inbox_total_sub() RETURNS trigger
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $$
begin
  update public.inbox_total set bytes = greatest(bytes - coalesce(octet_length(old.env), 0), 0) where id = 1;
  return null;
end $$;

CREATE FUNCTION public.inbox_no_change() RETURNS trigger
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $$
begin
  raise exception 'Umschläge werden nicht verändert';
end $$;

CREATE TRIGGER inbox_total_add BEFORE INSERT ON public.inbox FOR EACH ROW EXECUTE FUNCTION public.inbox_total_add();
CREATE TRIGGER inbox_total_sub AFTER DELETE ON public.inbox FOR EACH ROW EXECUTE FUNCTION public.inbox_total_sub();
CREATE TRIGGER inbox_no_change BEFORE UPDATE OF env ON public.inbox FOR EACH ROW EXECUTE FUNCTION public.inbox_no_change();
REVOKE ALL ON FUNCTION public.inbox_total_add() FROM PUBLIC;
REVOKE ALL ON FUNCTION public.inbox_total_sub() FROM PUBLIC;
REVOKE ALL ON FUNCTION public.inbox_no_change() FROM PUBLIC;

-- ======================================================================
-- Version 1.2: Umschläge pro Briefkasten und Stunde (nur Zahlen, nach der Stunde gelöscht)
-- ======================================================================
CREATE TABLE public.put_count (
    box text NOT NULL,
    stunde timestamp with time zone NOT NULL,
    klein integer NOT NULL DEFAULT 0,
    gross integer NOT NULL DEFAULT 0,
    PRIMARY KEY (box, stunde)
);

-- ======================================================================
-- Version 1.3: Notfall-Kontakte
-- ======================================================================
-- Ein Platz pro Notfall-Kontakt. Der Server weiß, dass es Notfall-Kontakte gibt und wie viele, aber nicht, wer sie sind.
-- v ist der SHA-256 eines Geheimnisses, das nur aus dem Code UND einem Schlüssel in der App des Kontakts entsteht.
CREATE TABLE public.helper_slots (
    slot text PRIMARY KEY,
    owner text NOT NULL,
    v text NOT NULL,
    need integer NOT NULL DEFAULT 1,
    tries integer NOT NULL DEFAULT 0,
    d text,
    fired timestamp with time zone
);
CREATE INDEX helper_slots_owner ON public.helper_slots (owner);
-- Nach dem Löschen: das Geheimnis, damit sich das Handy beim nächsten Start selbst leert. Kein Bezug zur ID, nach 400 Tagen weg.
CREATE TABLE public.helper_fired (
    slot text PRIMARY KEY,
    d text NOT NULL,
    at timestamp with time zone NOT NULL DEFAULT now()
);

-- Name: nk_check(...); Type: FUNCTION; Schema: public; Owner: -

CREATE FUNCTION public.nk_check(p_slots jsonb) RETURNS jsonb
    LANGUAGE plpgsql STABLE SECURITY DEFINER
    SET search_path TO ''
    AS $$
begin
  -- Fragt das Handy selbst, ob ein Notfall-Kontakt gelöscht hat. Zurück kommt das Geheimnis, das nur aus dem
  -- richtigen Code entsteht. Das Handy prüft es nach: Der Server allein kann kein Handy leeren.
  if p_slots is null or jsonb_typeof(p_slots) <> 'array' or jsonb_array_length(p_slots) > 5 then raise exception 'Ungültig'; end if;
  return coalesce((select jsonb_agg(d) from public.helper_fired where slot in (select jsonb_array_elements_text(p_slots))), '[]'::jsonb);
end $$;

-- Name: nk_fire(...); Type: FUNCTION; Schema: public; Owner: -

CREATE FUNCTION public.nk_fire(p_slot text, p_d text) RETURNS text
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

-- Name: nk_set(...); Type: FUNCTION; Schema: public; Owner: -

CREATE FUNCTION public.nk_set(p_id text, p_token text, p_slots jsonb, p_need integer) RETURNS void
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

REVOKE ALL ON FUNCTION public.nk_check(p_slots jsonb) FROM PUBLIC;
GRANT ALL ON FUNCTION public.nk_check(p_slots jsonb) TO anon;
REVOKE ALL ON FUNCTION public.nk_fire(p_slot text, p_d text) FROM PUBLIC;
GRANT ALL ON FUNCTION public.nk_fire(p_slot text, p_d text) TO anon;
REVOKE ALL ON FUNCTION public.nk_set(p_id text, p_token text, p_slots jsonb, p_need integer) FROM PUBLIC;
GRANT ALL ON FUNCTION public.nk_set(p_id text, p_token text, p_slots jsonb, p_need integer) TO anon;

-- ======================================================================
-- Version 1: Schutz in der Tiefe
-- ======================================================================
-- Zeilenschutz auf allen Tabellen, ohne Regeln: anon und authenticated sehen nichts,
-- selbst wenn einmal versehentlich ein Recht vergeben wird. Die Server-Funktionen laufen
-- als Eigentümer und sind davon nicht betroffen.
ALTER TABLE public.abuse_reports ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.bug_reports ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.claim_count ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.claim_log ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.deleted_ids ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.helper_fired ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.helper_slots ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.inbox ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.inbox_total ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.ip_salt ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.olm_ids ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.olm_otks ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.pin_vault ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.pq_keys ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.push_config ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.put_count ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.push_subs ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.rate_log ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.sessions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.users ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.verify_links ENABLE ROW LEVEL SECURITY;

-- Falls Supabase trotzdem Rechte vergeben hat: alles zurücknehmen. Die App kommt nur über die
-- freigegebenen Funktionen an Daten.
REVOKE ALL ON ALL TABLES IN SCHEMA public FROM anon, authenticated;
REVOKE ALL ON ALL SEQUENCES IN SCHEMA public FROM anon, authenticated;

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

-- ======================================================================
-- Version 1.5: Nur Anfragen über Server A und den Eingang (Befund R-5)
-- ======================================================================
CREATE OR REPLACE FUNCTION public.nur_eingang() RETURNS void
    LANGUAGE plpgsql STABLE SECURITY DEFINER
    SET search_path TO ''
    AS $$
begin
  -- Läuft vor jeder Anfrage an die Datenbank-Schnittstelle. "role" setzt PostgREST aus dem geprüften Schlüssel.
  if current_setting('role', true) = 'service_role' then return; end if;  -- notify.ts
  if public.gw_ok() then return; end if;                                  -- gateway.ts
  raise sqlstate 'PT403' using message = 'Kein Zugriff';
end $$;
REVOKE ALL ON FUNCTION public.nur_eingang() FROM PUBLIC;
GRANT EXECUTE ON FUNCTION public.nur_eingang() TO anon, authenticated, service_role;
-- Eingeschaltet wird das auf dem echten Server mit server_1_5.sql: alter role authenticator set pgrst.db_pre_request = 'public.nur_eingang'
