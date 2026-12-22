# Nachweise für One Message Secret (Version 1)

Dieser Ordner belegt, was One Message Secret über seine Sicherheit sagt. Jede Aussage hat einen Test,
den du selbst laufen lassen kannst. Die Tests stammen vom Entwickler; eine unabhängige Prüfung
durch eine Fachfirma ist vor dem Start in den App-Stores geplant.

## Inhalt

| Datei | Was sie belegt |
|---|---|
| `pruefsummen.md` | Prüfsumme (SHA-256) jeder veröffentlichten Version zum Vergleichen |
| `signatur_pruefen.py` | Ob `index.html` wirklich vom Entwickler unterschrieben ist |
| `schema.sql` | Der komplette Server: alle Tabellen, Funktionen und Rechte, ohne Daten |
| `pruefungen.sql`, `pruefen.sh` | 61 Prüfungen am Server-Code (S1 bis S10) |
| `kontrolle_echter_server.sql` | Abgleich: läuft auf dem echten Server genau dieser Code? |
| `notify.ts` | Die Funktion für Benachrichtigungen (ohne Inhalt, ohne Absender) |
| `app_nachweis.py` | Prüfungen an der echten App gegen den echten Server-Code (N1 bis N25) |
| `gleichzeitig_nachweis.py` | 8 Prüfungen: Die Grenzen am Server halten auch bei vielen gleichzeitigen Anfragen, auch die Gesamtgrenze über alle Briefkästen (G1 bis G8) |
| `update_nachweis.py` | 13 Prüfungen am Update-Schutz (U1 bis U13) und seine bekannte Lücke (Austausch von `sw.js`) |
| `bericht_*.md`, `bericht_server.txt`, `bericht_gleichzeitig.txt` | Ergebnisse des letzten Laufs |

## Was der Server speichert (alle 18 Tabellen)

| Tabelle | Inhalt |
|---|---|
| `users` | 64-stelliger Code statt ID, öffentlicher Schlüssel, Prüfsumme des Anmelde-Tokens, letzter Nutzungstag, gewählte Löschfrist, oberes Ende der Einmal-Code-Kette |
| `sessions` | Prüfsumme der Sitzung, Code, Ablaufzeit (höchstens 12 Stunden) |
| `inbox` | Empfänger-Code, verschlüsselter Umschlag, Zeitpunkt; gelöscht nach dem Abholen oder nach 30 Tagen |
| `inbox_total` | Eine Zahl: wie viele Bytes alle Umschläge zusammen belegen (für die Gesamtgrenze) |
| `olm_ids`, `olm_otks`, `pq_keys` | Öffentliche Schlüssel zum Verschlüsseln an diesen Nutzer |
| `pin_vault` | Nur bei PIN-Entsperren: Prüfsummen von PIN und Gerät, verschlüsseltes Geheimnis |
| `push_subs` | Benachrichtigungs-Adresse des Geräts, Code, Zeit der letzten Benachrichtigung |
| `push_config` | Schlüssel des Servers für Benachrichtigungen, nur für den Server lesbar |
| `verify_links` | Verschlüsselte Prüf-Links mit Ablaufzeit, nach einmal Abholen gelöscht |
| `rate_log` | Prüfwert der IP-Adresse (nicht die IP selbst), Art und Zeit einer Anfrage, nach 1 Stunde gelöscht (Schutz gegen Missbrauch) |
| `ip_salt` | Zufälliger Tagesschlüssel für diese Prüfwerte, nur für den Server lesbar, wird täglich ersetzt |
| `claim_count` | Ziel-Code und volle Stunde eines Schlüssel-Abrufs (für die Grenze 10 pro Stunde / 30 pro Tag), nach 24 Stunden gelöscht |
| `claim_log` | Alt, wird nicht mehr beschrieben (S6.3) |
| `deleted_ids` | Codes gelöschter IDs, damit niemand sie übernimmt |
| `abuse_reports`, `bug_reports` | Freiwillige Meldungen und Fehlerberichte, unverschlüsselt |

## 1. Ohne Technik: Fingerabdruck vergleichen

In der App: **Einstellungen > Sicherheitsstatus > Fingerabdruck dieser App-Version**.
Steht derselbe Wert in `pruefsummen.md`, hast du genau die veröffentlichte Datei.

## 2. Unterschrift prüfen

```
pip install cryptography
python3 signatur_pruefen.py ../index.html ../index.sig ../sw.js
```

Prüft dasselbe wie der Update-Schutz auf jedem Handy: Prüfsumme, Unterschrift mit einem der
Schlüssel aus `sw.js`, Build-Nummer.

## 3. Server-Code prüfen

Braucht PostgreSQL 15 oder neuer. Legt eine leere Datenbank an, lädt `schema.sql`, führt die
Prüfungen aus und löscht die Datenbank wieder.

```
sh pruefen.sh
```

Was geprüft wird, unter anderem: Der Server speichert keine Telefonnummer, E-Mail, Namen oder
sichtbare ID und keine echte IP-Adresse, nur einen täglich wechselnden Prüfwert (S1). Keine Tabelle ist von außen direkt lesbar (S2). Umschläge enthalten keinen
Absender und sind nach dem Abholen gelöscht (S3). Anmeldung mit Einmal-Codes, abgehörte Codes
sind wertlos (S4). PIN-Tresor ans Gerät gebunden (S5). Schlüssel-Abruf ohne eigene ID, Einmal-Schlüssel können nicht leergeräumt werden (S6).
Prüf-Links nur einmal (S7). Grenzen gegen Missbrauch (S8). Löschen entfernt alles (S9). Neu in Version 1 (S10): Gesamt-Speichergrenze mit genauem Zähler, Grenze auch ohne IP-Angabe, Zeilenschutz auf allen Tabellen, keine alten Funktionen ohne Gerätebindung, neue Tabellen und Funktionen bekommen keine Rechte von selbst.

Die Prüfung läuft wie auf einem frischen Supabase-Projekt: Dort bekommen neue Tabellen und Funktionen in `public` automatisch Rechte für `anon`. `pruefen.sh` stellt das nach, damit S2 zeigt, dass `schema.sql` das wirklich abschaltet.

## 4. App prüfen

Startet die echte App in mehreren Browsern gegen den echten Server-Code (aus `schema.sql`) und
schneidet alles mit, was an den Server geht.

```
pip install playwright "psycopg[binary]" cryptography
playwright install chromium
# oder ein vorhandenes Chrome nutzen: OM_CHROME=/usr/bin/google-chrome python3 app_nachweis.py
python3 app_nachweis.py
python3 update_nachweis.py
python3 gleichzeitig_nachweis.py
```

Was geprüft wird, unter anderem: Die sichtbare ID geht nie an den Server (N1). Fremde können nur
eine Nachricht schicken (N2). Tauscht der Server Schlüssel aus, fällt das bei der Prüfung auf (N3).
Kein Nachrichtentext im Netz oder auf dem Server, Umschläge mit vier festen Größen: Texte bis 500 Buchstaben sehen von außen gleich groß aus, bei längeren erkennt der Server die nächste Größe, nicht den Inhalt (N4). Ein bekannter
Schlüssel wird nie ersetzt (N5). Selbstlöschen und Einmal-Fotos (N6). Nichts Lesbares auf dem
Handy außer dem Nötigsten, auch nicht, mit wem man schreibt (N7). Einmal-Code-Anmeldung (N8). Keine Verbindung zu fremden
Adressen (N9). Wichtige Änderungen fragen nach und bestätigen (N19). Sicherung der ID: ohne Code und Passwort wertlos, enthält keine Chats, meldet das alte Handy ab und geht nur einmal (N20). Englisch ändert keine Nachrichten (N21). Face ID und Fingerabdruck öffnen nur nach echter Prüfung durch das Gerät, das Passwort bleibt gültig (N22). Gedrückt gehaltene Aufnahmen werden nie ungewollt geschickt (N23). Notfall-Code löscht alles (N10). Fremde mit veränderter App können niemanden in Gruppen stecken, sich nicht „Kundendienst“ nennen und nicht sehen, wann ihre Nachricht geöffnet wurde; Einladungs- und Prüf-Links gehen nur nach Rückfrage (N11). Bearbeiten nur durch den Absender und nur 15 Minuten lang, erneut Gesendetes kommt nie doppelt an, Links öffnen erst nach Rückfrage, Entwürfe bleiben in ihrem Chat (N12). Stumm auf Zeit, Archiv, Merken und mehrere Fotos (N13). Kontakt-Profil, Vorschau und Fotos ansehen (N14). Videos kommen vollständig an, ohne Ort und Gerät aus dem Original (N15). „Schreibt gerade“ nur, wenn beide es wollen (N16). Umfragen und Gruppen-Admins (N17). Angriffe eines Kontakts oder Servers mit veränderter Software: eingeschleuster Code, gefälschte Uhrzeit, Bild-Bomben, falsche Antworten (N18). Update-Schutz gegen veränderte, fremd
unterschriebene, unsignierte und ältere Versionen (U1 bis U6), auch auf einem neuen Gerät oder nach gelöschtem Speicher: dann Sperrseite statt App (U7 bis U9). Große Warnung, wenn `sw.js` ausgetauscht wird (U10). Nebenseiten wie `datenschutz.html` dürfen keine Skripte ausführen, und die gespeicherte App wird bei jedem Start mit der Unterschrift geprüft (U11 bis U13).

## 5. Für den Betreiber: echten Server abgleichen

`kontrolle_echter_server.sql` im Supabase SQL Editor ausführen. Die Abfrage ändert nichts.
Erwartet: „alles gleich“ und bei beiden Schutz-Zeilen „ja“.

## Für den Entwickler: sw.js ändern

Die App kennt die erlaubten Prüfsummen von `sw.js` (Konstante `SW_OK` in `index.html`) und warnt bei jeder anderen.
Reihenfolge deshalb immer: erst eine unterschriebene `index.html` mit der neuen Prüfsumme in `SW_OK` veröffentlichen,
erst danach die neue `sw.js` hochladen.

## Grenzen: was diese Tests nicht belegen

- Keine unabhängige Prüfung von One Message Secret: alle Tests stammen vom Entwickler.
- Die Server-Tests laufen auf einer Kopie aus `schema.sql`. Ob der echte Server genau diesen Code ausführt, zeigt nur `kontrolle_echter_server.sql`.
- Metadaten: Der Server sieht, an welchen Empfänger-Code wann ein Umschlag welcher Größenstufe geht. IP-Adressen speichert One Message Secret nicht, nur einen Prüfwert mit täglich wechselndem Schlüssel für höchstens 1 Stunde (gegen Missbrauch). Die Verbindung zum Server zeigt die IP aber trotzdem; ein Relay (Oblivious HTTP), das sie verbirgt, gibt es noch nicht; was der Anbieter Supabase selbst protokolliert, lässt sich hier nicht belegen. Benachrichtigungen laufen über Apple und Google, ohne Inhalt und Absender.
- Ein entsperrtes Handy, Schadsoftware oder Browser-Erweiterungen können mitlesen. Bildschirmfotos lassen sich nicht verhindern, auch nicht bei Einmal-Fotos.
- Die App liegt direkt unter `onemessagesecretmain.github.io` (eigenes Konto, nur dieses eine Repository). Damit laufen alle Seiten dieser Adresse durch den Update-Schutz; Nebenseiten bekommen keine Skripte. Wer das GitHub-Konto übernimmt, kann aber `sw.js` selbst austauschen (siehe unten).
- Große Umschläge (Fotos) können weiter blockiert werden, wenn jemand den Server über viele Adressen füllt. Textnachrichten gehen dann trotzdem bis zur Gesamtgrenze.
- Der Update-Schutz prüft nur `index.html`, nicht `sw.js` selbst. Wer das GitHub-Konto übernimmt und `sw.js` ohne Schlüssel hochlädt, bringt eine veränderte App beim zweiten Neuladen zum Laufen (nachgestellt, Hinweis in `bericht_update.md`). Ab Version 1.14.2 warnt die geprüfte App vorher groß davor (U10), verhindern kann sie es nicht. Beim allerersten Öffnen vertraut man außerdem einmal der Datei auf GitHub. Ganz schließen lässt sich das erst mit der Store-App.
- Was man beim Melden eines Nutzers freiwillig anhängt und Fehlerberichte gehen unverschlüsselt an den Server.
- Die geprüften Bibliotheken (vodozemac, noble) wurden von Fachfirmen in früheren Versionen geprüft, nicht in der Version in dieser App. Für ML-KEM (noble-post-quantum) und Argon2id (hash-wasm) ist keine fremde Prüfung bekannt.
