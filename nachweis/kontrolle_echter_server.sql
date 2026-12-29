-- onemessagesecret: Kontrolle, ob der ECHTE Server genau den offengelegten Code ausführt (Server Version 1.5).
-- Nur lesen, ändert nichts. Im Supabase SQL Editor einfügen und "Run" drücken.
-- Vergleicht pro Funktion getrennt: Code, Einstellungen (Rechte des Erstellers, Suchpfad) und
-- ob jeder im Internet sie aufrufen darf; pro Tabelle die Spalten und den Schutz.
-- Unterschiede nur bei Zeilenenden (Windows/Mac) oder Leerzeichen am Zeilenende zählen nicht.
-- Erwartet: "alles gleich" und bei allen drei Schutz-Zeilen "ja". Erwartete Werte aus schema.sql.

with f as (
  select 'Funktion' as art, p.proname || '(' || pg_get_function_identity_arguments(p.oid) || ')' as name,
    md5(btrim(regexp_replace(replace(p.prosrc, chr(13), ''), '[ \t]+$', '', 'gn'), E' \n\t')) as code,
    md5(p.prosecdef::text || '|' || coalesce(array_to_string(p.proconfig, ','), '')) as einst,
    has_function_privilege('anon', p.oid, 'EXECUTE')::text as anon
  from pg_proc p where p.pronamespace = 'public'::regnamespace
  union all
  select 'Tabelle', c.relname,
    md5(coalesce((select string_agg(a.attname || ':' || format_type(a.atttypid, a.atttypmod), ',' order by a.attnum)
                  from pg_attribute a where a.attrelid = c.oid and a.attnum > 0 and not a.attisdropped), '')),
    '-',
    (not has_table_privilege('anon', c.oid, 'SELECT') or (c.relrowsecurity and not exists (
              select 1 from pg_policies po where po.schemaname = 'public' and po.tablename = c.relname
              and po.roles && array['anon','public']::name[])))::text
  from pg_class c where c.relnamespace = 'public'::regnamespace and c.relkind = 'r'
),
erwartet(art, name, code, einst, anon) as (values
('Tabelle','abuse_reports','78405cb13e1960198421ff3ea657e0e5','-','true'),
  ('Tabelle','bug_reports','4eee36b427784ec4c7118b459ae9b931','-','true'),
  ('Tabelle','claim_count','ea87e877f895bdcc818bc0abf7aa7edd','-','true'),
  ('Tabelle','claim_log','0c50fae5716a136c43cc9995d220abe6','-','true'),
  ('Tabelle','deleted_ids','4f0b0f5ecb69947b0dedf31bf8331572','-','true'),
  ('Tabelle','helper_fired','5f4bbc705ddddd70753cb8d996f311fe','-','true'),
  ('Tabelle','helper_slots','3a5d581671c8dbe818b41157513621bf','-','true'),
  ('Tabelle','inbox','b8f6589c8dfffba36703b38bf27397e8','-','true'),
  ('Tabelle','inbox_total','17aac3166a63c36919f82c3cbe88a25f','-','true'),
  ('Tabelle','ip_salt','5a7929cfa674272e8e7991dd97bccbe0','-','true'),
  ('Tabelle','locked_ids','4f9c9e53b3ec3c310ea607ee8743ff35','-','true'),
  ('Tabelle','olm_ids','85301018a550ca195e44a437d352b1ad','-','true'),
  ('Tabelle','olm_otks','ef22e437bd13bdc0036f0d88f3e87db4','-','true'),
  ('Tabelle','pin_vault','5077c6401fa2149ca7b563f2f8707111','-','true'),
  ('Tabelle','pq_keys','e8e264d762cc5c03948279e3e2d93d35','-','true'),
  ('Tabelle','push_config','610419dfe70e17f0f171c86da2813b53','-','true'),
  ('Tabelle','push_subs','e78dbe972eaabe592f9e96fa5a20921a','-','true'),
  ('Tabelle','put_count','3069e206b560a8da99f4164d3fd31b69','-','true'),
  ('Tabelle','rate_log','77eaa0f1f34d2b5ac88bedf7efe70b94','-','true'),
  ('Tabelle','sessions','85e6b3156145c104a29014a0bbecb576','-','true'),
  ('Tabelle','users','ba0f91c3107698e13e80aa60ce21df04','-','true'),
  ('Tabelle','verify_links','32474891010303cfc4e6c24c42a92dfa','-','true'),
  ('Funktion','chain_setup(p_id text, p_token text, p_tip text)','d3b437573261c9e6d67dc63f689a69bc','7faab1deb7e4b50fed1da1a73918c256','true'),
  ('Funktion','check_login(p_id text, p_token text)','81fdaedee3513d6693647b537cc26364','7faab1deb7e4b50fed1da1a73918c256','false'),
  ('Funktion','claim_budget_ok(p_peer text)','04046a51a1f861d947e19b11c4f66835','7faab1deb7e4b50fed1da1a73918c256','false'),
  ('Funktion','delete_account(p_id text, p_token text)','7bef76b99e7732aa43c918b4603494b3','7faab1deb7e4b50fed1da1a73918c256','true'),
  ('Funktion','drop_sub(p_endpoint text)','f159b3a42408f4b69834b99004a066c8','7faab1deb7e4b50fed1da1a73918c256','false'),
  ('Funktion','get_key(p_id text)','fbdf99245a4b2bdb624cb88866ed6456','7faab1deb7e4b50fed1da1a73918c256','true'),
  ('Funktion','gw_ok()','33d210307876ade0bc648e5285defec0','7faab1deb7e4b50fed1da1a73918c256','false'),
  ('Funktion','id_entsperren(p_code text)','716d1a0d77613e60beeed31c6fbaa604','7faab1deb7e4b50fed1da1a73918c256','false'),
  ('Funktion','id_sperren(p_code text, p_grund text)','e2d4ad472b8656bd6a9964ba266349c9','7faab1deb7e4b50fed1da1a73918c256','false'),
  ('Funktion','inbox_ack(p_id text, p_token text, p_ids bigint[])','cf8c6a3ba0bed43a6a65098d301b0297','7faab1deb7e4b50fed1da1a73918c256','true'),
  ('Funktion','inbox_no_change()','b7465989de1cfb67073e90933f44c294','7faab1deb7e4b50fed1da1a73918c256','false'),
  ('Funktion','inbox_put(p_box text, p_env text)','45efeb819e7fcc1863d2f22cb2becd7b','7faab1deb7e4b50fed1da1a73918c256','false'),
  ('Funktion','inbox_put2(p_box text, p_env text, p_pow text)','1f6a31eed5386c47c4eacc23dba4689a','7faab1deb7e4b50fed1da1a73918c256','true'),
  ('Funktion','inbox_take(p_id text, p_token text)','637d2ef60443f4bb96f45d97cf97a48e','7faab1deb7e4b50fed1da1a73918c256','true'),
  ('Funktion','inbox_total_add()','4147735e8001a38b2bf1addbe74569d3','7faab1deb7e4b50fed1da1a73918c256','false'),
  ('Funktion','inbox_total_sub()','84446eda07d5e8763976b234b64e36b8','7faab1deb7e4b50fed1da1a73918c256','false'),
  ('Funktion','ip_tag()','fa430174f34ab9334aceea2d50bf1e42','7faab1deb7e4b50fed1da1a73918c256','false'),
  ('Funktion','login(p_id text, p_otp text)','819684e8272e12b3ddfc95da6c483e84','7faab1deb7e4b50fed1da1a73918c256','true'),
  ('Funktion','logout(p_id text, p_token text)','54ffcfe1742810c52f9c54a1fef780e6','7faab1deb7e4b50fed1da1a73918c256','true'),
  ('Funktion','nk_check(p_slots jsonb)','b9a2ae3b958d57f78668579c6f5f2a9b','7faab1deb7e4b50fed1da1a73918c256','true'),
  ('Funktion','nk_fire(p_slot text, p_d text)','d2af710fbc8e3f29ee67964819ceabba','7faab1deb7e4b50fed1da1a73918c256','true'),
  ('Funktion','nk_set(p_id text, p_token text, p_slots jsonb, p_need integer)','9abc08674201def4a68f26210f4a2872','7faab1deb7e4b50fed1da1a73918c256','true'),
  ('Funktion','nur_eingang()','12c43cc73bd4d607913ee25ce1c43fe7','7faab1deb7e4b50fed1da1a73918c256','true'),
  ('Funktion','olm_claim2(p_peer text)','e0a6586d8c305d6423580f3071dfe8bd','7faab1deb7e4b50fed1da1a73918c256','true'),
  ('Funktion','olm_count(p_id text, p_token text)','79a0dfe61ea08d700f5acaa9e6b4be4e','7faab1deb7e4b50fed1da1a73918c256','true'),
  ('Funktion','olm_identity(p_id text)','4794ed0f317298c1d747092c51282c65','7faab1deb7e4b50fed1da1a73918c256','true'),
  ('Funktion','olm_publish(p_id text, p_token text, p_ik text, p_sk text, p_otks jsonb, p_fallback jsonb)','50bb0fde7ff8bbeb26f71a188a5fd3a0','7faab1deb7e4b50fed1da1a73918c256','true'),
  ('Funktion','pin_clear(p_id text, p_token text)','2109a1b196a0ddf5f8310a99658c838a','7faab1deb7e4b50fed1da1a73918c256','true'),
  ('Funktion','pin_setup2(p_id text, p_token text, p_verifier text, p_secret text, p_device text)','464675cf32659932efb224c1c28b9284','7faab1deb7e4b50fed1da1a73918c256','true'),
  ('Funktion','pin_unlock2(p_id text, p_device text, p_verifier text)','649ac631776f9e35f8aa914e8c17d087','7faab1deb7e4b50fed1da1a73918c256','true'),
  ('Funktion','pq_get(p_id text)','2d0e1eff1d76df46674c04bd75410c42','7faab1deb7e4b50fed1da1a73918c256','true'),
  ('Funktion','pq_publish(p_id text, p_token text, p_pk text, p_sig text)','cf3a451e03db151f8fa92f3e98f346e4','7faab1deb7e4b50fed1da1a73918c256','true'),
  ('Funktion','purge_idle()','853013027230506f6e63fe66558cd499','7faab1deb7e4b50fed1da1a73918c256','false'),
  ('Funktion','purge_one(p_id text)','bc7b52fad06799a51ef552dab3e1be96','7faab1deb7e4b50fed1da1a73918c256','false'),
  ('Funktion','push_ring(p_box text)','45c0c28d36e52b58ce963dbfabfc5941','7faab1deb7e4b50fed1da1a73918c256','false'),
  ('Funktion','push_test(p_id text, p_token text)','749c485f2c552b1f884960006359a84c','7faab1deb7e4b50fed1da1a73918c256','false'),
  ('Funktion','rate_check(p_kind text, p_max integer, p_window interval)','eb521bdf90803d17bc9077bb147c855b','7faab1deb7e4b50fed1da1a73918c256','false'),
  ('Funktion','register(p_id text, p_key text, p_token text)','f71bada76f6368622c5e3723da960e61','7faab1deb7e4b50fed1da1a73918c256','true'),
  ('Funktion','remove_sub(p_id text, p_token text, p_endpoint text)','0f89f3e9e95585da8fef5e21be2ce11f','7faab1deb7e4b50fed1da1a73918c256','true'),
  ('Funktion','report_bug(p_id text, p_token text, p_text text, p_info text)','05809fb5dae2ecffc0c236cdf3c8a824','7faab1deb7e4b50fed1da1a73918c256','true'),
  ('Funktion','report_user(p_id text, p_token text, p_target text, p_target_id text, p_reason text, p_text text, p_evidence text)','876b1764f61f37de57d0067ba5e8f713','7faab1deb7e4b50fed1da1a73918c256','true'),
  ('Funktion','req_ip()','ede0e38ff6c10ae181b1366162f3e9bb','a2be2934f9488caf53044c45a8e7d997','false'),
  ('Funktion','save_sub(p_id text, p_token text, p_endpoint text)','3825711b114d4d4ea556857b2896a1cf','7faab1deb7e4b50fed1da1a73918c256','true'),
  ('Funktion','touch(p_id text, p_token text, p_days integer)','dbcb3a17928d4d65c48ecfacbbf8fc93','7faab1deb7e4b50fed1da1a73918c256','true'),
  ('Funktion','users_cleanup()','bf74b3fca6db0d4ac3b07023a5769215','7faab1deb7e4b50fed1da1a73918c256','false'),
  ('Funktion','vapid(p_public text, p_private jsonb)','7db27b1e9f8dee9caf1dd10bc1ec6bf0','7faab1deb7e4b50fed1da1a73918c256','false'),
  ('Funktion','verify_cancel(p_id text, p_token text, p_tok text)','df4cd8b664848929253a65239ffc1cab','7faab1deb7e4b50fed1da1a73918c256','true'),
  ('Funktion','verify_put(p_id text, p_token text, p_tok text, p_box text, p_hours integer)','36c3a253e089ba26ccb1a03e10d348b4','7faab1deb7e4b50fed1da1a73918c256','true'),
  ('Funktion','verify_take(p_tok text)','ffccbfea28d710cbdcc87e513918acef','7faab1deb7e4b50fed1da1a73918c256','true')
),
vergleich as (
  select coalesce(e.art, f.art) as art, coalesce(e.name, f.name) as name,
    case when f.name is null then 'fehlt' when e.name is null then 'zusätzlich'
         when e.code = f.code and e.einst = f.einst and e.anon = f.anon then 'gleich'
         else 'ANDERS:' || case when e.code <> f.code then ' Code' else '' end
                        || case when e.einst <> f.einst then ' Einstellung' else '' end
                        || case when e.anon <> f.anon then ' Zugriff' else '' end end as ergebnis
  from erwartet e full join f on f.art = e.art and f.name = e.name
),
schutz as (
  select 'Schutz' as art, 'Keine Tabelle für anon/authenticated direkt lesbar oder beschreibbar' as name,
    case when not exists (
      select 1 from pg_class c where c.relnamespace = 'public'::regnamespace and c.relkind = 'r'
      and exists (select 1 from unnest(array['anon','authenticated']) r(rol), unnest(array['SELECT','INSERT','UPDATE','DELETE']) p(priv)
                  where has_table_privilege(r.rol, c.oid, p.priv)
                  and (not c.relrowsecurity or exists (select 1 from pg_policies po where po.schemaname='public' and po.tablename=c.relname
                       and po.roles && array[r.rol,'public']::name[])))
    ) then 'ja' else 'NEIN' end as ergebnis
  union all
  select 'Schutz', 'Nur Anfragen über Server A und den Eingang (Version 1.5 eingeschaltet)',
    case when exists (select 1 from pg_db_role_setting d join pg_roles r on r.oid = d.setrole
      where r.rolname = 'authenticator' and 'pgrst.db_pre_request=public.nur_eingang' = any(d.setconfig)) then 'ja' else 'NEIN' end
  union all
  select 'Schutz', 'Interne Funktionen für anon/authenticated gesperrt',
    case when not exists (
      select 1 from pg_proc p where p.pronamespace = 'public'::regnamespace
      and p.proname in ('vapid','push_ring','push_test','drop_sub','purge_one','purge_idle','rate_check','check_login','inbox_put','users_cleanup','claim_budget_ok','ip_tag','req_ip','inbox_total_add','inbox_total_sub','inbox_no_change','gw_ok','id_sperren','id_entsperren')
      and (has_function_privilege('anon', p.oid, 'EXECUTE') or has_function_privilege('authenticated', p.oid, 'EXECUTE'))
    ) then 'ja' else 'NEIN' end
)
select art, name, ergebnis from (
  select 0 as o, art, name, ergebnis from schutz
  union all
  select 1, 'Gesamt', count(*) filter (where ergebnis = 'gleich') || ' von ' || (select count(*) from erwartet) || ' gleich',
    case when count(*) filter (where ergebnis <> 'gleich') = 0 then 'alles gleich' else count(*) filter (where ergebnis <> 'gleich') || ' Abweichungen' end
  from vergleich
  union all
  select 2, art, name, ergebnis from vergleich
) x order by o, (ergebnis in ('gleich','ja')), art, name;
