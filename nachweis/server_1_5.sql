-- onemessagesecret: Update auf Server Version 1.5
-- Im Supabase SQL Editor einfügen und "Run" drücken. Darf mehrmals laufen. Löscht nichts.
-- Setzt Version 1.4 voraus.
--   * Die Datenbank nimmt nur noch Anfragen an, die über Server A und den Eingang (gateway) kommen (Befund R-5).
-- Schaltet sich nur ein, wenn schon einmal eine Nachricht nachweislich über den Eingang kam. So kann niemand ausgesperrt werden,
-- weil das Geheimnis fehlt oder nicht passt.
-- NOTFALL, falls die App danach keine Verbindung mehr hat: server_1_5_aus.sql ausführen.
begin;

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

do $$
declare s text;
begin
  if to_regclass('public.locked_ids') is null then raise exception 'Zuerst server_1_4.sql ausführen'; end if;
  select decrypted_secret into s from vault.decrypted_secrets where name = 'om_gateway' limit 1;
  if s is null or length(s) < 32 then raise exception 'Das Geheimnis om_gateway fehlt im Tresor. Nichts geändert.'; end if;
  -- put_count wird nur beschrieben, wenn der Eingang sich richtig ausgewiesen hat.
  if not exists (select 1 from public.put_count) then
    raise exception 'Noch keine Nachricht über den Eingang gesehen. Schick in der App eine Nachricht und führe das hier danach noch einmal aus. Nichts geändert.';
  end if;
  execute 'alter role authenticator set pgrst.db_pre_request = ''public.nur_eingang''';
end $$;

commit;
notify pgrst, 'reload config';
notify pgrst, 'reload schema';
select case when exists (select 1 from pg_db_role_setting d join pg_roles r on r.oid = d.setrole
    where r.rolname = 'authenticator' and 'pgrst.db_pre_request=public.nur_eingang' = any(d.setconfig))
  then 'Version 1.5 aktiv' else 'FEHLER: Update nicht übernommen' end as ergebnis;
