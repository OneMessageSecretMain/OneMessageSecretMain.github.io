-- NOTFALL: schaltet nur die Sperre aus Server 1.5 wieder ab. Sonst ändert sich nichts.
alter role authenticator reset pgrst.db_pre_request;
notify pgrst, 'reload config';
select 'Sperre ist aus' as ergebnis;
