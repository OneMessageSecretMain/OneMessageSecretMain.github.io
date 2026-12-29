-- onemessagesecret: Nachweis-Prüfungen für den Server (Version 1.1)
-- Läuft auf einer FRISCHEN Datenbank mit schema.sql (siehe pruefen.sh).
-- Alles passiert in einer Transaktion, die am Ende zurückgerollt wird:
-- es bleiben keine Testdaten zurück.
-- Ausgabe: eine Zeile pro Prüfung, "BESTANDEN" oder "FEHLER".

\set ON_ERROR_STOP 1
\pset tuples_only on
\pset format unaligned
set client_min_messages = warning;
\o /dev/null
begin;

create temp table ergebnis(nr text, aussage text, ok boolean, info text default '');
create function pg_temp.pruef(p_nr text, p_aussage text, p_ok boolean, p_info text default '') returns void
language sql as $$ insert into ergebnis values (p_nr, p_aussage, coalesce(p_ok,false), coalesce(p_info,'')) $$;
-- Erwartet einen Fehler: gibt true zurück, wenn der Aufruf abgelehnt wurde
create function pg_temp.abgelehnt(p_sql text) returns boolean language plpgsql as $$
begin execute p_sql; return false; exception when others then return true; end $$;
-- Hash-Kette wie in der App: h(x) = SHA-256 der Bytes, n-mal
create function pg_temp.kette(x text, n int) returns text language plpgsql as $$
declare i int; begin for i in 1..n loop x := encode(sha256(decode(x,'hex')),'hex'); end loop; return x; end $$;
-- Rechenaufgabe lösen wie in der App (14 Null-Bits)
create function pg_temp.pow(p_box text, p_env text) returns text language plpgsql as $$
declare n int := 0; d bytea; pre text := p_box || ':' || encode(sha256(convert_to(p_env,'UTF8')),'hex') || ':';
begin loop d := sha256(convert_to(pre || n::text, 'UTF8')); if get_byte(d,0)=0 and get_byte(d,1)<4 then return n::text; end if; n := n+1; end loop; end $$;

-- Test-Nutzer A und B (IDs sind auf dem Server 64-stellige Codes, nie die sichtbare ID)
\set A '''aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa'''
\set B '''bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb'''
select public.register(:A, 'SCHLUESSEL-A', 'TOKEN-A');
select public.register(:B, 'SCHLUESSEL-B', 'TOKEN-B');

------------------------------------------------------------------
-- S1 Was der Server speichert
------------------------------------------------------------------
select pg_temp.pruef('S1.1','Nutzer-Tabelle hat keine Telefonnummer, E-Mail, Name oder sichtbare ID',
  (select array_agg(column_name::text order by column_name) from information_schema.columns where table_schema='public' and table_name='users')
  = array['chain_set','chain_tip','id','idle_days','last_seen','public_key','token_hash'],
  (select string_agg(column_name, ', ') from information_schema.columns where table_schema='public' and table_name='users'));
select pg_temp.pruef('S1.2','Briefkasten speichert keinen Absender: nur Empfänger-Code, Umschlag, Zeitpunkt',
  (select array_agg(column_name::text order by column_name) from information_schema.columns where table_schema='public' and table_name='inbox')
  = array['box','created_at','env','id']);
select pg_temp.pruef('S1.3','Server hat genau diese 22 Tabellen, keine versteckten (Liste in README.md erklärt)',
  (select array_agg(tablename::text order by tablename) from pg_tables where schemaname='public')
  = array['abuse_reports','bug_reports','claim_count','claim_log','deleted_ids','helper_fired','helper_slots','inbox','inbox_total','ip_salt','locked_ids','olm_ids','olm_otks','pin_vault','pq_keys','push_config','push_subs','put_count','rate_log','sessions','users','verify_links'],
  (select string_agg(tablename, ', ' order by tablename) from pg_tables where schemaname='public'));
select pg_temp.pruef('S1.4','Keine Spalte für IP-Adressen außer dem Prüfwert im Zähler gegen Missbrauch (rate_log.ip_hash)',
  (select array_agg(table_name||'.'||column_name) from information_schema.columns where table_schema='public' and column_name ~* '(^ip$|_ip$|^ip_|addr)') = array['rate_log.ip_hash']);
select set_config('request.headers','{"x-forwarded-for":"203.0.113.7"}', true);
insert into public.rate_log(ip_hash,kind,at) values ('alt','put', now() - interval '2 hours');
select public.get_key(:A);
select public.register('cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc','K','T');
select pg_temp.pruef('S1.5','IP-Einträge älter als 1 Stunde werden gelöscht',
  not exists (select 1 from public.rate_log where at < now() - interval '1 hour'));
select pg_temp.pruef('S1.6','Die echte IP-Adresse wird nicht gespeichert, nur ein 64-stelliger Prüfwert',
  exists (select 1 from public.rate_log) and not exists (select 1 from public.rate_log where ip_hash like '%203.0.113.7%' or ip_hash !~ '^[0-9a-f]{64}$'));
update public.ip_salt set day = current_date - 1;
select public.get_key('x'); select public.register('ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff0001','K','T');
select pg_temp.pruef('S1.7','Der Schlüssel für die Prüfwerte wechselt täglich, der alte wird gelöscht: gleiche Adresse, neuer Tag, anderer Prüfwert',
  (select count(*) from public.ip_salt) = 1 and (select day from public.ip_salt) = current_date
  and (select count(*) from public.rate_log where kind = 'register' and ip_hash <> encode(sha256(convert_to('onemessage-ohne-ip','UTF8')),'hex')) = 2
  and (select count(distinct ip_hash) from public.rate_log where kind = 'register' and ip_hash <> encode(sha256(convert_to('onemessage-ohne-ip','UTF8')),'hex')) = 2);
-- Für die folgenden Prüfungen ohne IP-Angabe (die Grenzen pro Adresse prüft S8)
select set_config('request.headers','{}', true);

------------------------------------------------------------------
-- S2 Zugriff von außen (Rolle anon = jeder im Internet mit dem öffentlichen Schlüssel)
------------------------------------------------------------------
select pg_temp.pruef('S2.1','Keine Tabelle ist von außen direkt lesbar',
  not exists (select 1 from pg_tables t where t.schemaname='public'
    and has_table_privilege('anon', format('public.%I',t.tablename), 'SELECT')
    and (not t.rowsecurity or exists (select 1 from pg_policies p where p.schemaname='public' and p.tablename=t.tablename
         and (p.roles && array['anon','public']::name[]) and p.cmd in ('SELECT','ALL')))),
  coalesce((select string_agg(t.tablename, ', ') from pg_tables t where t.schemaname='public'
    and has_table_privilege('anon', format('public.%I',t.tablename), 'SELECT')
    and (not t.rowsecurity or exists (select 1 from pg_policies p where p.schemaname='public' and p.tablename=t.tablename
         and (p.roles && array['anon','public']::name[]) and p.cmd in ('SELECT','ALL')))),''));
select pg_temp.pruef('S2.2','Keine Tabelle ist von außen direkt beschreibbar',
  not exists (select 1 from pg_tables t where t.schemaname='public'
    and (has_table_privilege('anon', format('public.%I',t.tablename), 'INSERT') or has_table_privilege('anon', format('public.%I',t.tablename), 'UPDATE') or has_table_privilege('anon', format('public.%I',t.tablename), 'DELETE'))
    and (not t.rowsecurity or exists (select 1 from pg_policies p where p.schemaname='public' and p.tablename=t.tablename
         and (p.roles && array['anon','public']::name[]) and p.cmd <> 'SELECT'))));
select pg_temp.pruef('S2.3','Interne Funktionen (Push-Schlüssel, Klingeln, Löschen, Anmelde-Prüfung) sind von außen nicht aufrufbar',
  not exists (select 1 from pg_proc where pronamespace='public'::regnamespace
    and proname in ('vapid','push_ring','push_test','drop_sub','purge_one','purge_idle','rate_check','check_login','inbox_put','ip_tag','req_ip','gw_ok')
    and has_function_privilege('anon', oid, 'EXECUTE')),
  coalesce((select string_agg(proname, ', ') from pg_proc where pronamespace='public'::regnamespace
    and proname in ('vapid','push_ring','push_test','drop_sub','purge_one','purge_idle','rate_check','check_login','inbox_put','ip_tag','req_ip','gw_ok')
    and has_function_privilege('anon', oid, 'EXECUTE')),''));
select pg_temp.pruef('S2.4','Alle Server-Funktionen laufen mit festem Suchpfad (kein Unterschieben fremder Tabellen)',
  not exists (select 1 from pg_proc where pronamespace='public'::regnamespace and prosecdef
    and not coalesce(proconfig::text like '%search_path=%', false)),
  coalesce((select string_agg(proname, ', ') from pg_proc where pronamespace='public'::regnamespace and prosecdef
    and not coalesce(proconfig::text like '%search_path=%', false)),''));

------------------------------------------------------------------
-- S3 Briefkasten
------------------------------------------------------------------
select pg_temp.pruef('S3.1','Einwerfen ohne Rechenaufgabe wird abgelehnt',
  pg_temp.abgelehnt($$select public.inbox_put2('bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb','UMSCHLAG',null)$$));
select pg_temp.pruef('S3.2','Einwerfen mit falscher Lösung wird abgelehnt',
  pg_temp.abgelehnt($$select public.inbox_put2('bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb','UMSCHLAG','zzzz')$$)
  and pg_temp.pow(:B,'UMSCHLAG') <> 'zzzz');
select public.inbox_put2(:B, rpad('UMSCHLAG1',2856,'A'), pg_temp.pow(:B,rpad('UMSCHLAG1',2856,'A')));
select public.inbox_put2(:B, rpad('UMSCHLAG2',2856,'A'), pg_temp.pow(:B,rpad('UMSCHLAG2',2856,'A')));
select pg_temp.pruef('S3.3','Einwerfen mit richtiger Lösung geht, gespeichert wird nur Empfänger-Code und Umschlag',
  (select count(*) from public.inbox where box=:B) = 2);
select pg_temp.pruef('S3.4','Abholen ohne Anmeldung wird abgelehnt',
  pg_temp.abgelehnt($$select * from public.inbox_take('bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb','FALSCH')$$));
select pg_temp.pruef('S3.5','Fremder Briefkasten: A bekommt mit eigener Anmeldung nichts aus Bs Briefkasten',
  (select count(*) from public.inbox_take(:A,'TOKEN-A')) = 0);
create temp table geholt as select * from public.inbox_take(:B,'TOKEN-B');
select pg_temp.pruef('S3.6','B holt genau seine 2 Umschläge ab', (select count(*) from geholt) = 2);
select public.inbox_ack(:B,'TOKEN-B',(select array_agg(id) from geholt));
select pg_temp.pruef('S3.7','Nach dem Bestätigen sind die Umschläge vom Server gelöscht',
  not exists (select 1 from public.inbox where box=:B));
insert into public.inbox(box,env,created_at) values (:B,'ALT', now() - interval '31 days');
select count(*) from public.inbox_take(:B,'TOKEN-B');
select pg_temp.pruef('S3.8','Nicht abgeholte Umschläge werden nach 30 Tagen gelöscht',
  not exists (select 1 from public.inbox where env='ALT'));
insert into public.inbox(box,env) select :A, 'X' from generate_series(1,500);
select pg_temp.pruef('S3.9','Briefkasten nimmt höchstens 500 Umschläge an (Schutz gegen Zumüllen)',
  pg_temp.abgelehnt($$select public.inbox_put('aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa',repeat('Y',2856))$$));
delete from public.inbox where box=:A;
select pg_temp.pruef('S3.10','Einwerfen an unbekannte Empfänger wird abgelehnt',
  pg_temp.abgelehnt($$select public.inbox_put2('dddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd',repeat('U',2856), pg_temp.pow('dddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd',repeat('U',2856)))$$));
create function pg_temp.geht(p_box text, n int) returns boolean language plpgsql as $$
begin perform public.inbox_put(p_box, repeat('A', n)); return true; exception when others then return false; end $$;
select pg_temp.pruef('S3.11','Briefkasten nimmt nur die 4 festen Größen der App an, alles andere (zu klein, zu groß, 61 MB) nicht',
  pg_temp.geht(:A,2856) and pg_temp.geht(:A,21972) and pg_temp.geht(:A,174888) and pg_temp.geht(:A,699176)
  and not pg_temp.geht(:A,10) and not pg_temp.geht(:A,2857) and not pg_temp.geht(:A,699177) and not pg_temp.geht(:A,61000000)
  and pg_temp.abgelehnt($$select public.inbox_put('aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa',repeat('<',2856))$$));
do $$ declare i int; begin for i in 1..60 loop perform pg_temp.geht(repeat('a',64), 699176); end loop; end $$;
select pg_temp.pruef('S3.12','Ein Briefkasten fasst höchstens 20 MB',
  (select sum(octet_length(env)) from public.inbox where box=:A) between 15000000 and 20000000);
delete from public.inbox where box=:A;
insert into public.inbox(box,env) select 'angreifer', repeat('A',1000000) from generate_series(1,200);
select pg_temp.pruef('S3.13','Füllt jemand den Server mit großen Umschlägen, gehen Textnachrichten trotzdem weiter',
  pg_temp.geht(:A,2856) and not pg_temp.geht(:A,699176));
delete from public.inbox;

------------------------------------------------------------------
-- S4 Anmeldung mit Einmal-Codes (Hash-Kette)
------------------------------------------------------------------
-- Geheimer Startwert nur auf dem Handy; der Server bekommt nur das obere Ende h^100
select public.chain_setup(:A, 'TOKEN-A', pg_temp.kette(repeat('ab',32),100));
select pg_temp.pruef('S4.1','Nach dem Einrichten der Kette gilt der feste Token nicht mehr',
  pg_temp.abgelehnt($$select public.check_login('aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa','TOKEN-A')$$));
select pg_temp.pruef('S4.2','Server speichert vom Code nur das obere Kettenende, keinen Startwert',
  (select chain_tip from public.users where id=:A) = pg_temp.kette(repeat('ab',32),100));
create temp table sitzung as select public.login(:A, pg_temp.kette(repeat('ab',32),99)) as tok;
select pg_temp.pruef('S4.3','Richtiger Einmal-Code ergibt eine Sitzung (64 Zeichen)', (select length(tok) from sitzung) = 64);
select pg_temp.pruef('S4.4','Sitzung wird auf dem Server nur als Prüfsumme gespeichert, nicht im Klartext',
  not exists (select 1 from public.sessions where token_hash = (select tok from sitzung))
  and exists (select 1 from public.sessions where token_hash = encode(sha256(convert_to((select tok from sitzung),'UTF8')),'hex')));
select pg_temp.pruef('S4.5','Derselbe Einmal-Code geht kein zweites Mal (abgehört = wertlos)',
  pg_temp.abgelehnt(format('select public.login(%L,%L)', :A, pg_temp.kette(repeat('ab',32),99))));
select pg_temp.pruef('S4.6','Ein fremder Code wird abgelehnt',
  pg_temp.abgelehnt(format('select public.login(%L,%L)', :A, repeat('cd',32))));
update public.sessions set expires = now() - interval '1 minute' where user_id=:A;
select pg_temp.pruef('S4.7','Abgelaufene Sitzung (nach 12 Stunden) wird abgelehnt',
  pg_temp.abgelehnt(format('select public.check_login(%L,%L)', :A, (select tok from sitzung))));
create temp table s2 as select public.login(:A, pg_temp.kette(repeat('ab',32),98)) as tok;
select pg_temp.pruef('S4.8','Neue Sitzung gilt höchstens 12 Stunden',
  (select expires from public.sessions where token_hash=encode(sha256(convert_to((select tok from s2),'UTF8')),'hex')) <= now() + interval '12 hours 1 second');
select public.logout(:A, (select tok from s2));
select pg_temp.pruef('S4.9','Abmelden löscht die Sitzung',
  pg_temp.abgelehnt(format('select public.check_login(%L,%L)', :A, (select tok from s2))));

------------------------------------------------------------------
-- S5 PIN-Tresor
------------------------------------------------------------------
create temp table s3 as select public.login(:A, pg_temp.kette(repeat('ab',32),97)) as tok;
select public.pin_setup2(:A, (select tok from s3), 'PRUEF', 'GEHEIM', repeat('D',40));
select pg_temp.pruef('S5.1','PIN-Prüfwert und Gerät liegen nur als Prüfsumme auf dem Server',
  (select verifier <> 'PRUEF' and device_hash <> repeat('D',40) from public.pin_vault where user_id=:A));
select pg_temp.pruef('S5.2','Richtige PIN mit richtigem Gerät gibt das Server-Geheimnis heraus',
  public.pin_unlock2(:A, repeat('D',40), 'PRUEF') = 'GEHEIM');
select pg_temp.pruef('S5.3','Ohne das Gerät gibt es das Geheimnis nicht, auch mit richtiger PIN',
  coalesce(public.pin_unlock2(:A, repeat('X',40), 'PRUEF'),'') <> 'GEHEIM');
do $$ declare i int; begin for i in 1..30 loop perform public.pin_unlock2('aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa', repeat('X',40), 'falsch'); end loop; end $$;
select pg_temp.pruef('S5.4','Fremde ohne das Gerät können den Tresor nicht durch Fehlversuche löschen lassen',
  exists (select 1 from public.pin_vault where user_id=:A));
do $$ declare i int; begin for i in 1..10 loop perform public.pin_unlock2('aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa', repeat('D',40), 'falsch'); end loop; end $$;
select pg_temp.pruef('S5.5','Nach 10 falschen PINs auf dem Gerät wird das Server-Geheimnis gelöscht (dann nur noch Passwort)',
  not exists (select 1 from public.pin_vault where user_id=:A));

------------------------------------------------------------------
-- S6 Schlüssel-Abruf
------------------------------------------------------------------
create temp table s4 as select public.login(:A, pg_temp.kette(repeat('ab',32),96)) as tok;
select public.olm_publish(:A, (select tok from s4), 'IK', 'SK',
  (select jsonb_agg(jsonb_build_object('k','K'||g,'s','S'||g)) from generate_series(1,3) g),
  jsonb_build_object('k','FB','s','FS'));
select pg_temp.pruef('S6.1','Schlüssel-Abruf braucht keine eigene ID (Server erfährt nicht, wer abruft)',
  (select pronargs from pg_proc where proname='olm_claim2' and pronamespace='public'::regnamespace) = 1
  and public.olm_claim2(:A) is not null);
create temp table geholt2 as select (public.olm_claim2(:A))->>'k' as k from generate_series(1,2);
select pg_temp.pruef('S6.2','Jeder Einmal-Schlüssel wird nur einmal herausgegeben und danach gelöscht',
  (select count(distinct k) from geholt2) = 2 and not exists (select 1 from public.olm_otks where user_id=:A and not fallback));
select pg_temp.pruef('S6.3','Abrufe werden nicht mit Absender protokolliert (claim_log bleibt leer)',
  not exists (select 1 from public.claim_log));

-- Einmal-Schlüssel dürfen nicht leergeräumt werden: pro Empfänger 10 pro Stunde, 30 pro Tag
\set T '''dddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd'''
insert into public.olm_ids (user_id, ik, sk) values (:T, 'IK', 'SK');
insert into public.olm_otks (user_id, k, sig) select :T, 'T'||g, 'S' from generate_series(1,50) g;
insert into public.olm_otks (user_id, k, sig, fallback) values (:T, 'TFB', 'S', true);
create function pg_temp.ziehen(n int, netz text) returns setof text language plpgsql as $$
declare i int; begin for i in 1..n loop
  perform set_config('request.headers', json_build_object('x-forwarded-for', netz || i)::text, true);
  return next (public.olm_claim2(repeat('d',64)))->>'k'; end loop;
  perform set_config('request.headers', '{}', true); end $$;
create temp table t1 as select pg_temp.ziehen(15, '10.1.0.') as k;
select pg_temp.pruef('S6.4','Pro Empfänger höchstens 10 Einmal-Schlüssel pro Stunde, egal von wie vielen Adressen (danach Ersatz-Schlüssel)',
  (select count(*) from t1 where k like 'T%' and k <> 'TFB') = 10 and (select count(*) from t1 where k = 'TFB') = 5);
update public.claim_count set at = at - interval '2 hours' where target = :T;
create temp table t2 as select pg_temp.ziehen(15, '10.2.0.') as k;
update public.claim_count set at = at - interval '2 hours' where target = :T;
create temp table t3 as select pg_temp.ziehen(15, '10.3.0.') as k;
select pg_temp.pruef('S6.5','Pro Empfänger höchstens 30 Abrufe pro Tag mit Einmal-Schlüssel, der Vorrat wird nie leer',
  (select count(*) from t3 where k <> 'TFB') = 0
  and (select count(*) from public.olm_otks where user_id = :T and not fallback) >= 20);
select pg_temp.pruef('S6.6','Abruf-Zähler speichert nur Empfänger-Code und volle Stunde, keinen Absender und keine Adresse',
  (select string_agg(attname, ',' order by attnum) from pg_attribute where attrelid = 'public.claim_count'::regclass and attnum > 0 and not attisdropped) = 'target,at'
  and not exists (select 1 from public.claim_count where at <> date_trunc('hour', at))
  and not has_function_privilege('anon', 'public.claim_budget_ok(text)', 'EXECUTE'));

------------------------------------------------------------------
-- S7 Prüf-Links
------------------------------------------------------------------
create temp table s5 as select public.login(:A, pg_temp.kette(repeat('ab',32),95)) as tok;
select public.verify_put(:A, (select tok from s5), 'LINK1', 'VERSCHLUESSELT', 1);
select pg_temp.pruef('S7.1','Prüf-Link kann genau einmal abgeholt werden',
  public.verify_take('LINK1') = 'VERSCHLUESSELT' and public.verify_take('LINK1') is null);
select public.verify_put(:A, (select tok from s5), 'LINK2', 'V2', 1);
update public.verify_links set expires_at = now() - interval '1 second' where tok='LINK2';
select pg_temp.pruef('S7.2','Abgelaufener Prüf-Link wird nicht herausgegeben', public.verify_take('LINK2') is null);

------------------------------------------------------------------
-- S8 Missbrauchs-Grenzen
------------------------------------------------------------------
select set_config('request.headers','{"x-forwarded-for":"192.0.2.55"}', true);
do $$ declare i int; begin for i in 1..5 loop perform public.register(lpad(i::text,64,'e'),'K','T'); end loop; end $$;
select pg_temp.pruef('S8.1','Höchstens 5 neue IDs pro Stunde von einer Adresse',
  pg_temp.abgelehnt($$select public.register(lpad('6',64,'e'),'K','T')$$));
do $$ declare i int; begin for i in 1..30 loop perform public.pin_unlock2('ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff','geraet','x'); end loop; end $$;
select pg_temp.pruef('S8.2','Höchstens 30 PIN-Versuche pro 10 Minuten von einer Adresse',
  pg_temp.abgelehnt($$select public.pin_unlock2('ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff','geraet','x')$$));
select set_config('request.headers','{}', true);
create temp table s7 as select public.login(:A, pg_temp.kette(repeat('ab',32),94)) as tok;
select pg_temp.pruef('S8.3','Alle Textfelder haben Längen-Grenzen: Fehlerbericht, Meldung, Prüf-Link, Schlüssel, Push-Adresse',
  pg_temp.abgelehnt(format('select public.report_bug(%L,%L,repeat(''x'',20000000),'''')', :A, (select tok from s7)))
  and pg_temp.abgelehnt(format('select public.report_user(%L,%L,''z'',''z'',''z'',repeat(''x'',5000),'''')', :A, (select tok from s7)))
  and pg_temp.abgelehnt(format('select public.verify_put(%L,%L,''t'',repeat(''x'',5000),1)', :A, (select tok from s7)))
  and pg_temp.abgelehnt(format('select public.pq_publish(%L,%L,repeat(''x'',5000),''s'')', :A, (select tok from s7)))
  and pg_temp.abgelehnt(format('select public.save_sub(%L,%L,''https://''||repeat(''x'',5000))', :A, (select tok from s7)))
  and pg_temp.abgelehnt(format('select public.olm_publish(%L,%L,''IK'',''SK'',jsonb_build_array(jsonb_build_object(''k'',repeat(''x'',5000),''s'',''s'')),null)', :A, (select tok from s7)))
  and pg_temp.abgelehnt($$select public.register(repeat('9',64), repeat('x',5000), 'T')$$));

------------------------------------------------------------------
-- S9 Löschen
------------------------------------------------------------------
create temp table s6 as select public.login(:A, pg_temp.kette(repeat('ab',32),93)) as tok;
select public.pin_setup2(:A, (select tok from s6), 'P', 'G', repeat('D',40));
select public.pq_publish(:A, (select tok from s6), 'PK', 'SIG');
select public.save_sub(:A, (select tok from s6), 'https://push.example/abc');
insert into public.inbox(box,env) values (:A,'U');
select public.delete_account(:A, (select tok from s6));
select pg_temp.pruef('S9.1','ID löschen entfernt alles zu dieser ID vom Server',
  not exists (select 1 from public.users where id=:A) and not exists (select 1 from public.inbox where box=:A)
  and not exists (select 1 from public.olm_ids where user_id=:A) and not exists (select 1 from public.olm_otks where user_id=:A)
  and not exists (select 1 from public.pin_vault where user_id=:A) and not exists (select 1 from public.pq_keys where user_id=:A)
  and not exists (select 1 from public.push_subs where user_id=:A) and not exists (select 1 from public.verify_links where owner=:A));
select pg_temp.pruef('S9.2','Nach dem Löschen sind auch alle Sitzungen der ID ungültig',
  not exists (select 1 from public.sessions where user_id=:A));
select pg_temp.pruef('S9.3','Eine gelöschte ID kann nicht neu angemeldet (übernommen) werden',
  pg_temp.abgelehnt(format('select public.register(%L,%L,%L)', :A, 'FREMD', 'FREMD')));
update public.users set last_seen = current_date - 8, idle_days = 7 where id=:B;
select public.touch('cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc','T',180);
select pg_temp.pruef('S9.4','Unbenutzte IDs werden nach der gewählten Zeit automatisch gelöscht',
  not exists (select 1 from public.users where id=:B));


------------------------------------------------------------------
-- S10 Neu in Version 1 (onemessagesecret)
------------------------------------------------------------------
select pg_temp.pruef('S10.1','Der Speicher-Zähler stimmt genau mit allen gespeicherten Umschlägen überein',
  (select bytes from public.inbox_total) = (select coalesce(sum(octet_length(env)),0) from public.inbox));
update public.inbox_total set bytes = 200000000 - 1000;
select set_config('request.headers','{"x-forwarded-for":"198.51.100.10"}', true);
select pg_temp.pruef('S10.2','Gesamtgrenze über alle Briefkästen: über 200 MB wird kein großer Umschlag mehr angenommen',
  pg_temp.abgelehnt(format('select public.inbox_put(%L,%L)', 'cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc', repeat('A',174888))));
update public.inbox_total set bytes = 300000000 - 1000;
select pg_temp.pruef('S10.3','Gesamtgrenze: über 300 MB wird gar nichts mehr angenommen, auch keine Textnachricht',
  pg_temp.abgelehnt(format('select public.inbox_put(%L,%L)', 'cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc', repeat('A',2856))));
update public.inbox_total set bytes = (select coalesce(sum(octet_length(env)),0) from public.inbox);
insert into public.inbox (box, env) values ('cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc', repeat('A',2856));
select pg_temp.pruef('S10.4','Gespeicherte Umschläge lassen sich nicht nachträglich verändern',
  pg_temp.abgelehnt('update public.inbox set env = env'));
select set_config('request.headers','{}', true);
delete from public.rate_log where ip_hash = encode(sha256(convert_to('onemessage-ohne-ip','UTF8')),'hex');
do $$ declare i int; begin for i in 1..50 loop
  perform public.register(lpad(to_hex(i), 64, 'd'), 'K', 'T'); end loop; end $$;
select pg_temp.pruef('S10.5','Ohne IP-Angabe gilt trotzdem eine Grenze: 50 neue IDs pro Stunde, die 51. wird abgelehnt',
  pg_temp.abgelehnt(format('select public.register(%L,%L,%L)', repeat('e',64), 'K', 'T')));
select pg_temp.pruef('S10.6','Zeilenschutz (RLS) ist auf allen Tabellen eingeschaltet',
  not exists (select 1 from pg_class c where c.relnamespace='public'::regnamespace and c.relkind='r' and not c.relrowsecurity),
  (select string_agg(relname, ', ') from pg_class c where c.relnamespace='public'::regnamespace and c.relkind='r' and not c.relrowsecurity));
select pg_temp.pruef('S10.7','Die alten Funktionen ohne Gerätebindung gibt es nicht mehr (pin_setup, pin_unlock, olm_claim)',
  not exists (select 1 from pg_proc where pronamespace='public'::regnamespace and proname in ('pin_setup','pin_unlock','olm_claim')));
create table public.zz_neu (x int);
create function public.zz_neu_f() returns int language sql as 'select 1';
select pg_temp.pruef('S10.8','Neue Tabellen und Funktionen bekommen keine Rechte von selbst (Supabase-Standard abgeschaltet)',
  not has_table_privilege('anon','public.zz_neu','SELECT') and not has_table_privilege('authenticated','public.zz_neu','SELECT')
  and not has_function_privilege('anon','public.zz_neu_f()','EXECUTE'));

------------------------------------------------------------------
-- S11 Version 1.1: Eingang über Server A und B (keine echte IP mehr am Server)
------------------------------------------------------------------
-- Nachbau des Supabase-Tresors (Vault) für die Prüfung. Auf Supabase gibt es ihn schon.
create schema if not exists vault;
create table if not exists vault.decrypted_secrets (name text, decrypted_secret text);
\set GW '''gw-geheimnis-0123456789abcdef0123456789abcdef'''
\set T1 '''11111111111111111111111111111111aaaaaaaaaaaaaaaa'''
\set T2 '''22222222222222222222222222222222bbbbbbbbbbbbbbbb'''
create function pg_temp.kopf(j text) returns text language sql as $$ select set_config('request.headers', j, true) $$;
create function pg_temp.reg_n(n int, pre text) returns int language plpgsql as $$
declare i int; ok int := 0;
begin for i in 1..n loop
  begin perform public.register(pre || lpad(i::text, 64 - length(pre), '0'), 'K', 'T'); ok := ok + 1; exception when others then null; end;
end loop; return ok; end $$;
delete from public.rate_log;
-- Ohne Tresor-Eintrag: Eingang wird nie anerkannt, auch mit irgendeinem Geheimnis.
select pg_temp.kopf('{"x-om-gw":"gw-geheimnis-0123456789abcdef0123456789abcdef","x-om-tag":"11111111111111111111111111111111aaaaaaaaaaaaaaaa"}');
select pg_temp.pruef('S11.1','Ohne Eintrag im Tresor erkennt der Server keinen Eingang (sicherer Standard)', not public.gw_ok());
insert into vault.decrypted_secrets values ('om_gateway', :GW);
select pg_temp.kopf('{"x-om-gw":"falsch-falsch-falsch-falsch-falsch-falsch-00","x-om-tag":"11111111111111111111111111111111aaaaaaaaaaaaaaaa","x-forwarded-for":"198.51.100.9"}');
create temp table v(a text); insert into v select public.ip_tag();
select pg_temp.kopf('{"x-forwarded-for":"198.51.100.9"}');
select pg_temp.pruef('S11.2','Gefälschter Eingang (falsches Geheimnis): der mitgeschickte Prüfwert wird ignoriert, es zählt wie bisher die Adresse',
  (select a from v) = public.ip_tag() and not public.gw_ok());
select pg_temp.kopf('{"x-om-gw":"gw-geheimnis-0123456789abcdef0123456789abcdef","x-om-tag":"11111111111111111111111111111111aaaaaaaaaaaaaaaa","x-forwarded-for":"198.51.100.9"}');
delete from v; insert into v select public.ip_tag();
select pg_temp.kopf('{"x-om-gw":"gw-geheimnis-0123456789abcdef0123456789abcdef","x-om-tag":"11111111111111111111111111111111aaaaaaaaaaaaaaaa","x-forwarded-for":"203.0.113.50","cf-connecting-ip":"203.0.113.51"}');
select pg_temp.pruef('S11.3','Über den Eingang werden Adress-Kopfzeilen gar nicht beachtet: andere IP, gleicher Prüfwert von Server A, gleiches Ergebnis',
  public.gw_ok() and (select a from v) = public.ip_tag() and public.ip_tag() ~ '^[0-9a-f]{64}$');
select pg_temp.pruef('S11.4','Gespeichert wird auch über den Eingang nur ein neuer 64-stelliger Prüfwert, nicht der Wert von Server A',
  public.ip_tag() <> '11111111111111111111111111111111aaaaaaaaaaaaaaaa' and position('1111111111' in public.ip_tag()) = 0);
select pg_temp.pruef('S11.5','Grenze pro Prüfwert von Server A: 5 neue IDs pro Stunde, die 6. wird abgelehnt',
  pg_temp.reg_n(6, 'e1') = 5);
select pg_temp.kopf('{"x-om-gw":"gw-geheimnis-0123456789abcdef0123456789abcdef","x-om-tag":"22222222222222222222222222222222bbbbbbbbbbbbbbbb"}');
select pg_temp.pruef('S11.6','Ein anderer Prüfwert (andere Adresse bei Server A) hat seinen eigenen Zähler',
  pg_temp.reg_n(2, 'e2') = 2);
select pg_temp.kopf('{"x-om-gw":"gw-geheimnis-0123456789abcdef0123456789abcdef","x-om-tag":"KEIN-GUELTIGER-WERT"}');
select pg_temp.pruef('S11.7','Eingang ohne gültigen Prüfwert: gemeinsamer Topf mit 20-facher Grenze (100 neue IDs), die 101. wird abgelehnt',
  public.ip_tag() = 'gateway' and pg_temp.reg_n(101, 'e3') = 100);
update vault.decrypted_secrets set decrypted_secret = 'zu-kurz' where name = 'om_gateway';
select pg_temp.kopf('{"x-om-gw":"zu-kurz","x-om-tag":"11111111111111111111111111111111aaaaaaaaaaaaaaaa"}');
select pg_temp.pruef('S11.8','Ein zu kurzes Geheimnis (unter 32 Zeichen) wird nie anerkannt', not public.gw_ok());
select pg_temp.pruef('S11.9','Von außen (anon) nicht aufrufbar: Eingangs-Prüfung und Prüfwert-Berechnung',
  not has_function_privilege('anon','public.gw_ok()','EXECUTE') and not has_function_privilege('anon','public.ip_tag()','EXECUTE'));
select pg_temp.kopf('{}');
-- ---------- S12 Server Version 1.2 ----------
update vault.decrypted_secrets set decrypted_secret = :GW where name = 'om_gateway';
select pg_temp.kopf('{"x-om-gw":"gw-geheimnis-0123456789abcdef0123456789abcdef"}');
insert into public.users(id, public_key, token_hash) select lpad(x, 64, '0'), 'K', encode(sha256(convert_to('T','UTF8')),'hex') from unnest(array['c1','c2','c3']) x;
create function pg_temp.wirft(b text, n int) returns text language plpgsql as $$ begin perform public.inbox_put(lpad(b,64,'0'), rpad('A', n, 'A')); return 'ok'; exception when others then return sqlerrm; end $$;
insert into public.put_count values (lpad('c1',64,'0'), date_trunc('hour', now()), 0, 1499), (lpad('c1',64,'0'), date_trunc('hour', now()) - interval '1 hour', 5, 5);
select pg_temp.pruef('S12.1','Grenze pro Briefkasten: der 1500. große Umschlag in einer Stunde geht noch, der nächste wird abgelehnt',
  pg_temp.wirft('c1',174888) = 'ok' and pg_temp.wirft('c1',174888) like 'Zu viele%');
select pg_temp.pruef('S12.2','Ein gefluteter Briefkasten blockiert die anderen nicht (kein gemeinsamer Topf mehr), auch Text an ihn selbst geht weiter',
  pg_temp.wirft('c2',174888) = 'ok' and pg_temp.wirft('c1',2856) = 'ok');
select pg_temp.pruef('S12.3','Die Zahlen der letzten Stunde werden gelöscht, und es wird kein Eintrag pro Umschlag mehr gespeichert',
  not exists (select 1 from public.put_count where stunde < date_trunc('hour', now())) and not exists (select 1 from public.rate_log where kind in ('put','gross') and ip_hash = encode(sha256(convert_to('onemessage-vermittler','UTF8')),'hex')));
insert into public.push_subs(endpoint, user_id) values ('https://fcm.googleapis.com/x', lpad('c2',64,'0'));
create function pg_temp.klingel(n int, abstand interval) returns int language plpgsql as $$ declare k int := 0; begin
  for i in 1..n loop k := k + (select count(*) from public.push_ring(lpad('c2',64,'0'))); update public.push_subs set last_push = last_push - abstand; end loop; return k; end $$;
select pg_temp.pruef('S12.4','Klingel-Bremse: Wird die Post nicht abgeholt, klingelt es 30-mal ganz normal, danach höchstens jede Minute',
  pg_temp.klingel(30, interval '11 seconds') = 30 and pg_temp.klingel(5, interval '11 seconds') = 0 and pg_temp.klingel(1, interval '61 seconds') = 1 and pg_temp.klingel(1, interval '1 second') = 1 and pg_temp.klingel(1, interval '1 second') = 0);
select count(*) from public.inbox_take(lpad('c2',64,'0'), 'T');
update public.push_subs set last_push = now() - interval '11 seconds' where user_id = lpad('c2',64,'0');
select pg_temp.pruef('S12.5','Wer seine App öffnet und die Post abholt, wird danach wieder normal benachrichtigt',
  (select rings from public.push_subs where user_id = lpad('c2',64,'0')) = 0 and pg_temp.klingel(1, interval '11 seconds') = 1);
insert into public.abuse_reports(reporter, target_code, reason) values (lpad('c1',64,'0'), lpad('c2',64,'0'), 'Spam'), (lpad('c3',64,'0'), lpad('c2',64,'0'), 'Spam');
insert into public.bug_reports(user_id, report) values (lpad('c3',64,'0'), 'x');
select public.delete_account(lpad('c1',64,'0'), 'T'), public.purge_one(lpad('c3',64,'0'));
select pg_temp.pruef('S12.6','Nach dem Löschen einer ID (selbst oder automatisch) steht sie nicht mehr als Melder in Meldungen, die Meldung selbst bleibt zur Bearbeitung',
  (select count(*) from public.abuse_reports where target_code = lpad('c2',64,'0')) = 2 and not exists (select 1 from public.abuse_reports where reporter in (lpad('c1',64,'0'), lpad('c3',64,'0')))
  and not exists (select 1 from public.bug_reports where user_id = lpad('c3',64,'0')) and not exists (select 1 from public.put_count where box = lpad('c1',64,'0')));
select pg_temp.pruef('S12.7','Die neue Zähl-Tabelle ist von außen nicht lesbar und nicht beschreibbar',
  not has_table_privilege('anon','public.put_count','SELECT') and not has_table_privilege('anon','public.put_count','INSERT') and (select relrowsecurity from pg_class where oid = 'public.put_count'::regclass));
select pg_temp.kopf('{}');
-- ---------- S13 Server Version 1.3: Notfall-Kontakte ----------
select pg_temp.kopf('{"x-om-gw":"gw-geheimnis-0123456789abcdef0123456789abcdef","x-om-tag":"33333333333333333333333333333333cccccccccccccccc"}');
insert into public.users(id, public_key, token_hash) select lpad(x, 64, '0'), 'K', encode(sha256(convert_to('T','UTF8')),'hex') from unnest(array['d1','d2','d3','d4']) x;
create function pg_temp.d(x text) returns text language sql as $$ select encode(sha256(convert_to('geheim'||x,'UTF8')),'hex') $$;
create function pg_temp.v(x text) returns text language sql as $$ select encode(sha256(decode(pg_temp.d(x),'hex')),'hex') $$;
create function pg_temp.slots(variadic x text[]) returns jsonb language sql as $$ select coalesce(jsonb_agg(jsonb_build_object('s', lpad(y,64,'a'), 'v', pg_temp.v(y))), '[]') from unnest(x) y $$;
create function pg_temp.nk(o text, t text, s jsonb, n int) returns text language plpgsql as $$ begin perform public.nk_set(lpad(o,64,'0'), t, s, n); return 'ok'; exception when others then return sqlerrm; end $$;
create temp table x13(k text, ok boolean);
insert into x13 select '1', pg_temp.nk('d1','FALSCH',pg_temp.slots('b1'),1) <> 'ok' and pg_temp.nk('d1','T',pg_temp.slots('b1','b2','b3','b4','b5','b6'),1) <> 'ok' and pg_temp.nk('d1','T','[{"s":"x","v":"y"}]',1) <> 'ok'
  and pg_temp.nk('d1','T',pg_temp.slots('b1'),2) <> 'ok' and pg_temp.nk('d1','T','{}',1) <> 'ok' and pg_temp.nk('d1','T',pg_temp.slots('b1','b2'),1) = 'ok';
select pg_temp.pruef('S13.1','Notfall-Plätze anlegen: nur angemeldet, höchstens 5, nur gültige Werte, „zwei zusammen“ braucht mindestens zwei',
  (select ok from x13 where k = '1') and (select count(*) from public.helper_slots where owner = lpad('d1',64,'0')) = 2);
select pg_temp.pruef('S13.2','Niemand kann den Notfall-Platz einer anderen ID überschreiben',
  pg_temp.nk('d2','T',pg_temp.slots('b1'),1) <> 'ok' and (select owner from public.helper_slots where slot = lpad('b1',64,'a')) = lpad('d1',64,'0'));
create temp table w13(i int, a text);
do $$ begin for i in 1..6 loop insert into w13 values (i, public.nk_fire(lpad('b1',64,'a'), pg_temp.d('falsch'))); end loop; end $$;
select pg_temp.pruef('S13.3','Fünf falsche Codes sperren den Platz, danach geht auch der richtige nicht mehr. Die ID bleibt',
  (select string_agg(a, ',' order by i) from w13) = 'falsch:4,falsch:3,falsch:2,falsch:1,falsch:0,gesperrt' and public.nk_fire(lpad('b1',64,'a'), pg_temp.d('b1')) = 'gesperrt'
  and exists (select 1 from public.users where id = lpad('d1',64,'0')) and public.nk_check(jsonb_build_array(lpad('b1',64,'a'))) = '[]');
select pg_temp.nk('d1','T',pg_temp.slots('b1','b2'),1);
insert into x13 select '4', public.nk_fire(lpad('b1',64,'a'), pg_temp.d('b1')) = 'gesperrt' and pg_temp.nk('d1','T',jsonb_build_array(jsonb_build_object('s',lpad('b1',64,'a'),'v',pg_temp.v('neu')), pg_temp.slots('b2')->0),1) = 'ok';
select pg_temp.pruef('S13.4','Erneutes Speichern hebt die Sperre nicht auf, erst ein neuer Code',
  (select ok from x13 where k = '4') and (select tries from public.helper_slots where slot = lpad('b1',64,'a')) = 0);
insert into public.inbox(box, env) values (lpad('d1',64,'0'), 'x'); insert into public.push_subs(endpoint, user_id) values ('https://fcm.googleapis.com/d1', lpad('d1',64,'0'));
insert into x13 select '5', public.nk_fire(lpad('b2',64,'a'), pg_temp.d('b2')) = 'weg';
select pg_temp.pruef('S13.5','Der richtige Code löscht ID, Post, Geräte und Plätze sofort, die ID bleibt gesperrt',
  (select ok from x13 where k = '5') and not exists (select 1 from public.users where id = lpad('d1',64,'0')) and not exists (select 1 from public.inbox where box = lpad('d1',64,'0'))
  and not exists (select 1 from public.push_subs where user_id = lpad('d1',64,'0')) and not exists (select 1 from public.helper_slots where owner = lpad('d1',64,'0')) and exists (select 1 from public.deleted_ids where id = lpad('d1',64,'0')));
select pg_temp.pruef('S13.6','Das Handy bekommt danach das Geheimnis zum Nachprüfen, und nur für den benutzten Platz. Gespeichert ist kein Bezug zur ID',
  public.nk_check(jsonb_build_array(lpad('b1',64,'a'), lpad('b2',64,'a'))) = jsonb_build_array(pg_temp.d('b2')) and public.nk_fire(lpad('b2',64,'a'), pg_temp.d('b2')) = 'weg'
  and (select string_agg(column_name, ',' order by ordinal_position) from information_schema.columns where table_schema = 'public' and table_name = 'helper_fired') = 'slot,d,at');
select pg_temp.nk('d2','T',pg_temp.slots('c1','c2','c3'),2);
insert into w13 values (11, public.nk_fire(lpad('c1',64,'a'), pg_temp.d('c1'))), (12, public.nk_fire(lpad('c1',64,'a'), pg_temp.d('c1')));
update public.helper_slots set fired = now() - interval '25 hours' where slot = lpad('c1',64,'a');
insert into w13 values (13, public.nk_fire(lpad('c2',64,'a'), pg_temp.d('c2')));
select pg_temp.pruef('S13.7','„Zwei zusammen“: Einer allein reicht nie, auch nicht doppelt, und nach 24 Stunden zählt sein Code nicht mehr. Bis dahin verrät der Server nichts',
  (select string_agg(a, ',' order by i) from w13 where i > 10) = 'warten,warten,warten' and exists (select 1 from public.users where id = lpad('d2',64,'0')) and public.nk_check(jsonb_build_array(lpad('c1',64,'a'), lpad('c2',64,'a'))) = '[]');
insert into x13 select '8', public.nk_fire(lpad('c3',64,'a'), pg_temp.d('c3')) = 'weg';
select pg_temp.pruef('S13.8','„Zwei zusammen“: Der zweite Code innerhalb von 24 Stunden löscht, das Handy bekommt beide Geheimnisse',
  (select ok from x13 where k = '8') and not exists (select 1 from public.users where id = lpad('d2',64,'0')) and jsonb_array_length(public.nk_check(jsonb_build_array(lpad('c1',64,'a'), lpad('c2',64,'a'), lpad('c3',64,'a')))) = 2);
select pg_temp.nk('d3','T',pg_temp.slots('e1'),1), pg_temp.nk('d4','T',pg_temp.slots('e2'),1); select public.delete_account(lpad('d3',64,'0'),'T'); select pg_temp.nk('d4','T','[]',1);
select pg_temp.pruef('S13.9','Entfernte Notfall-Kontakte und gelöschte IDs hinterlassen keinen Platz, der Code tut dann nichts mehr',
  public.nk_fire(lpad('e1',64,'a'), pg_temp.d('e1')) = 'unbekannt' and public.nk_fire(lpad('e2',64,'a'), pg_temp.d('e2')) = 'unbekannt' and exists (select 1 from public.users where id = lpad('d4',64,'0')));
select pg_temp.pruef('S13.10','Die neuen Tabellen sind von außen nicht lesbar und nicht beschreibbar',
  not exists (select 1 from unnest(array['helper_slots','helper_fired']) t, unnest(array['SELECT','INSERT','UPDATE','DELETE']) r where has_table_privilege('anon', 'public.'||t, r)) and (select bool_and(relrowsecurity) from pg_class where oid in ('public.helper_slots'::regclass,'public.helper_fired'::regclass)));
-- S14 Version 1.4: IDs sperren
delete from public.rate_log;
select public.register(lpad('f1',64,'0'), 'KEY-F1', 'TF1'); select public.register(lpad('f2',64,'0'), 'KEY-F2', 'TF2');
create temp table x14(k text primary key, ok boolean);
create function pg_temp.fehler(p_sql text) returns text language plpgsql as $$ begin execute p_sql; return 'ok'; exception when others then return sqlerrm; end $$;
insert into public.push_subs(endpoint, user_id) values ('https://fcm.googleapis.com/f1', lpad('f1',64,'0'));
insert into public.pq_keys(user_id, pk, sig) values (lpad('f1',64,'0'), 'PK', 'SIG'), (lpad('f2',64,'0'), 'PK', 'SIG');
insert into x14 select 'vorher', pg_temp.fehler($$select public.touch(lpad('f1',64,'0'),'TF1',180)$$) = 'ok' and pg_temp.wirft('f1',2856) = 'ok' and public.get_key(lpad('f1',64,'0')) = 'KEY-F1' and public.pq_get(lpad('f1',64,'0')) is not null;
select pg_temp.pruef('S14.1','Eine unbekannte ID lässt sich nicht sperren', public.id_sperren(lpad('99',64,'0'), 'x') like 'Diese ID gibt es nicht%' and not exists (select 1 from public.locked_ids));
insert into x14 select 'sperren', public.id_sperren(lpad('f1',64,'0'), 'Grund') = 'gesperrt';
select pg_temp.pruef('S14.2','Gesperrte ID: Anmeldung, Empfangen und Schlüssel für neue Kontakte gehen nicht mehr, vorher gingen sie, andere IDs sind nicht betroffen',
  (select bool_and(ok) from x14) and pg_temp.fehler($$select public.touch(lpad('f1',64,'0'),'TF1',180)$$) = 'ID gesperrt' and pg_temp.wirft('f1',2856) <> 'ok' and public.get_key(lpad('f1',64,'0')) is null and public.pq_get(lpad('f1',64,'0')) is null
  and not exists (select 1 from public.push_subs where user_id = lpad('f1',64,'0')) and pg_temp.fehler($$select public.touch(lpad('f2',64,'0'),'TF2',180)$$) = 'ok' and public.get_key(lpad('f2',64,'0')) = 'KEY-F2');
select pg_temp.pruef('S14.3','Mit falschem Token erfährt niemand, ob eine ID gesperrt ist', pg_temp.fehler($$select public.touch(lpad('f1',64,'0'),'FALSCH',180)$$) = 'Anmeldung fehlgeschlagen');
insert into x14 select 'auf', public.id_entsperren(lpad('f1',64,'0')) = 'entsperrt' and public.id_entsperren(lpad('f1',64,'0')) = 'war nicht gesperrt';
select pg_temp.pruef('S14.4','Entsperren stellt alles wieder her', (select ok from x14 where k = 'auf') and pg_temp.fehler($$select public.touch(lpad('f1',64,'0'),'TF1',180)$$) = 'ok' and pg_temp.wirft('f1',2856) = 'ok' and public.get_key(lpad('f1',64,'0')) = 'KEY-F1');
insert into x14 select 'nochmal', public.id_sperren(lpad('f1',64,'0'), 'Grund') = 'gesperrt'; select public.delete_account(lpad('f1',64,'0'), 'TF1');
select pg_temp.pruef('S14.5','Eine gesperrte ID lässt sich vom Besitzer löschen, danach ist auch der Sperr-Eintrag weg', not exists (select 1 from public.users where id = lpad('f1',64,'0')) and not exists (select 1 from public.locked_ids) and exists (select 1 from public.deleted_ids where id = lpad('f1',64,'0')));
select pg_temp.pruef('S14.6','Sperren kann von außen niemand, die Tabelle ist nicht lesbar', not exists (select 1 from unnest(array['anon','authenticated']) r where has_function_privilege(r,'public.id_sperren(text,text)','EXECUTE') or has_function_privilege(r,'public.id_entsperren(text)','EXECUTE') or has_table_privilege(r,'public.locked_ids','SELECT')) and (select relrowsecurity from pg_class where oid = 'public.locked_ids'::regclass));
-- S15 Version 1.5: Nur noch über Server A und den Eingang
select pg_temp.kopf('{}'); insert into x14 select 'ohne', pg_temp.fehler('select public.nur_eingang()') = 'Kein Zugriff';
select pg_temp.kopf('{"x-om-gw":"falsch-falsch-falsch-falsch-falsch-falsch"}'); insert into x14 select 'falsch', pg_temp.fehler('select public.nur_eingang()') = 'Kein Zugriff';
select pg_temp.kopf('{"x-om-gw":"gw-geheimnis-0123456789abcdef0123456789abcdef"}'); insert into x14 select 'richtig', pg_temp.fehler('select public.nur_eingang()') = 'ok';
grant execute on function pg_temp.fehler(text) to service_role; select pg_temp.kopf('{}'); set local role service_role; select pg_temp.fehler('select public.nur_eingang()') as dienst \gset
reset role;
select pg_temp.pruef('S15.1','Ohne das Geheimnis des Eingangs oder mit einem falschen lehnt die Datenbank jede Anfrage ab, mit dem richtigen nicht', (select bool_and(ok) from x14 where k in ('ohne','falsch','richtig')), (select string_agg(k||ok,',') from x14));
select pg_temp.pruef('S15.2','Der Dienst für Benachrichtigungen (service_role) wird nicht ausgesperrt', :'dienst' = 'ok', :'dienst');
select pg_temp.kopf('{}');
------------------------------------------------------------------
\o
select case when ok then 'BESTANDEN' else 'FEHLER   ' end || '  ' || nr || '  ' || aussage
       || case when info <> '' and not ok then '  [' || info || ']' else '' end
from ergebnis order by string_to_array(substr(nr,2),'.')::int[];
select '';
select 'Ergebnis: ' || count(*) filter (where ok) || ' von ' || count(*) || ' bestanden' from ergebnis;
rollback;
