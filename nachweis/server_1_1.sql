-- onemessagesecret: Update auf Server Version 1.1 (Vermittler + Eingang)
-- Im Supabase SQL Editor einfügen und "Run" drücken. Darf mehrmals laufen. Löscht keine Daten.
-- Danach im selben Fenster die Zeile aus dem Schlüssel-Werkzeug ausführen, die mit
--   select vault.create_secret(
-- beginnt. Erst dann erkennt der Server den Eingang.

CREATE OR REPLACE FUNCTION public.gw_ok() RETURNS boolean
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

CREATE OR REPLACE FUNCTION public.ip_tag() RETURNS text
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

CREATE OR REPLACE FUNCTION public.rate_check(p_kind text, p_max integer, p_window interval) RETURNS void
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

REVOKE ALL ON FUNCTION public.gw_ok() FROM PUBLIC;
REVOKE ALL ON FUNCTION public.gw_ok() FROM anon, authenticated;
REVOKE ALL ON FUNCTION public.ip_tag() FROM PUBLIC;
REVOKE ALL ON FUNCTION public.ip_tag() FROM anon, authenticated;
REVOKE ALL ON FUNCTION public.rate_check(text, integer, interval) FROM PUBLIC;
REVOKE ALL ON FUNCTION public.rate_check(text, integer, interval) FROM anon, authenticated;

-- Kontrolle: muss "Version 1.1 aktiv" zeigen.
select case when exists (select 1 from pg_proc where proname = 'gw_ok' and pronamespace = 'public'::regnamespace)
  then 'Version 1.1 aktiv' else 'FEHLER: Update nicht übernommen' end as ergebnis;
