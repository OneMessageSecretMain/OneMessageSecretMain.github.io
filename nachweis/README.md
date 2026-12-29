# Nachweise für One Message Secret (Version 1.9)

Dieser Ordner belegt, was One Message Secret über seine Sicherheit sagt. Jede Aussage hat einen Test,
den du selbst laufen lassen kannst. Die Tests stammen vom Entwickler; eine unabhängige Prüfung
durch eine Fachfirma ist vor dem Start in den App-Stores geplant.

## Neu in Version 1.1: Server A und Server B

Die App spricht nicht mehr direkt mit dem Server, sondern über zwei getrennte Stellen, nach dem Vorbild von
Oblivious HTTP (RFC 9458) mit HPKE (RFC 9180):

- **Server A, Vermittler** (`vermittler.js`, Cloudflare Worker): sieht die IP-Adresse des Geräts, aber nur
  verschlüsselte, gepolsterte Bytes. Er weiß nicht, wer man ist, an wen man schreibt oder was man abruft.
  Er speichert nichts und gibt die IP nie weiter.
- **Server B, Eingang** (`gateway.ts`, Supabase Edge Function): öffnet die Anfrage, ruft die freigegebenen
  Funktionen aus `schema.sql` auf und schickt die Antwort verschlüsselt zurück. Er sieht nie die echte IP.

Grenzen gegen Missbrauch: Server A zählt pro Adresse im Arbeitsspeicher. Für Anmeldung, neue IDs, Schlüssel-Abruf
und PIN gibt er Server B einen stündlich wechselnden Prüfwert mit, aus dem sich die IP nicht berechnen lässt.
Umschläge abgeben und Lesen bekommen keinen Prüfwert, damit Server B Absender nicht gruppieren kann.
Damit die App beim Abrufen nicht ständig fragen muss (Gratis-Grenzen), wartet Server B bis zu 8 Sekunden auf neue Post (länger bricht Supabase die Anfrage ab).
Die App prüft bei jedem Start selbst, ob Server B ihre IP sieht, und warnt sonst dauerhaft.

## Neu in Version 1.9: Ablenk-Passwort, Verifizierungs-Code, Rechner-Tarnung entfernt

Version 1.8 wurde nie einzeln veröffentlicht, ihr Inhalt ist hier enthalten (`build_app18.py`, `build_app19.py`). Braucht **Server Version 1.4**, danach **1.5**. `vermittler.js` und `sw.js` sind unverändert.

- **Ablenk-Passwort** (N62, N63): Ein zweites Passwort öffnet einen zweiten, echten Bereich mit eigener ID, eigenen Kontakten und eigenen Chats. Der Hauptbereich bleibt dabei verschlossen.
  Im Gerätespeicher liegt bei **jedem** ein gleich aufgebautes und gleich großes Feld, auch ohne Ablenk-Passwort (dann Zufall), so sieht man nicht, ob es eins gibt (N63.1, N63.4).
  Grenze: Das schützt vor jemandem, der die entsperrte App ansieht, nicht vor einer gründlichen Untersuchung. Die Chat-Datenbank des zweiten Bereichs, die Größe des Felds bei viel Benutzung
  und die Netzwerk-Verbindung können Hinweise geben. „Alle Daten löschen“ und der Notfall-Code leeren beide Bereiche.
- **Rechner-Tarnung entfernt** (N58.3, N62.3): Wer sie benutzt hat, kommt mit dem Passwort oder der bisherigen Rechnung weiter hinein und sieht einmal einen Hinweis.
- **Verifizierungs-Code** (N53): 30 zufällige Ziffern, 24 Stunden gültig, einmal benutzbar, fünf Versuche. Der Code geht nie über die Server. Wer ihn eingibt, schickt nur eine Prüfsumme über den Schlüssel, den seine App sieht:
  Hat jemand Schlüssel ausgetauscht, passt auch der richtige Code nicht (N53.7).
- **Einmal ansehen** (N54): Fotos und jetzt auch Videos werden gelöscht, **bevor** sie gezeigt werden. Bis 1.7 ließ sich ein Einmal-Foto nach dem Neuladen noch einmal öffnen. Bildschirmfotos kann die App nicht verhindern.
- **Gesperrte IDs** (N56, S14): Nach geprüfter Meldung kann der Betreiber eine ID sperren. Sie kann dann nichts mehr empfangen und keine neuen Kontakte bekommen, löschen geht weiter.
  Grenze: Umschläge tragen keinen Absender. Das Senden sperrt deshalb nur die App, eine nachgebaute App könnte an bestehende Kontakte weiter senden.
- **Veränderter Update-Schutz sperrt die App** (N59), geführte Einrichtung „Höchster Schutz“ (N57), alle Emojis, Foto zuschneiden, Aufnahme anhalten (N55), ungelesene Chats deutlicher (N60), Mindestalter 18, `kinderschutz.html`.
- **Verschlüsselungs-Bibliotheken aktualisiert** (`omc19.sh`): noble post-quantum 0.8.1, hashes 2.5.1, ciphers 2.5.0, hash-wasm 4.13.0. Verfahren und Formate bleiben gleich, alte und neue Fassung rechnen dasselbe.

## Neu in Server Version 1.4 und 1.5

- **1.4** (`server_1_4.sql`): Tabelle `locked_ids`, Funktionen `id_sperren` und `id_entsperren` (nur von Hand im SQL Editor), Prüfung darauf in sieben vorhandenen Funktionen (S14).
- **1.5** (`server_1_5.sql`): Die Datenbank nimmt nur noch Anfragen an, die über Server A und den Eingang kommen. Bis 1.4 konnte eine nachgebaute App Server A umgehen und die Datenbank direkt fragen (S15).
  Schaltet sich nur ein, wenn vorher schon eine Nachricht nachweislich über den Eingang kam. `server_1_5_aus.sql` schaltet es im Notfall wieder ab.

## Neu in Version 1.7: Notfallschutz ohne Umwege, Chat-Schloss, Kontakte löschen, einheitliche Sprache

Der Server bleibt unverändert (Version 1.3). Verschlüsselung, IDs, `vermittler.js` und `sw.js` ebenfalls (`build_app17.py`, `app17.js`, `app17b.js`, `app17.css`, `englisch17.json`; neue Wortwahl in `texte17.py`).

- **Internetverbindung erforderlich** (N43): Mit einem Notfall-Kontakt öffnet sich die App erst, wenn der Server geantwortet hat. Wer ein gestohlenes Gerät offline hält,
  kommt so auch mit richtigem Passwort nicht hinein. Ist die offene App fünf Minuten ohne Verbindung, sperrt sie sich. Abschaltbar.
  Grenze: Das setzt die App durch. Wer den Speicher kopiert und das Passwort kennt, umgeht es.
- **Schutz abschalten nur mit Passwort** (N42.3, N42.4): Notfall-Kontakte entfernen, neuer Code, Fehlversuche, Hilferuf, Warnungen und längere Sperrzeiten.
- **Wartezeit unabhängig von der Uhr** (N42.4): Das Vorstellen der Geräteuhr verkürzt sie nicht mehr. Bis 1.6 war das möglich.
- **Einfache Passwörter und PINs** werden abgelehnt (N42.1). PIN jetzt bis 16 Ziffern.
- **Sperren bei Inaktivität** (N44): am Anfang aus, 1 bis 15 Minuten, mit Hinweis zehn Sekunden vorher.
- **Chats bei allen Kontakten löschen** (N45): am Anfang aus. Eingeschaltet bekommen die Kontakte Ende-zu-Ende verschlüsselt die Prüfwerte der Notfall-Plätze. Ihre Apps löschen den Chat
  nur, wenn der Server das echte Geheimnis liefert; eine bloße Behauptung reicht nicht. Der Server sieht, dass nach einem Platz gefragt wird, aber nicht, wer fragt.
- **Android** fragt etwa einmal pro Stunde auch im Hintergrund nach, ob ein Notfall-Kontakt gelöscht hat, und bittet die Tastatur, sich nichts zu merken.
- **Kontakt löschen, Anfrage ablehnen** (N46, N52): Chat, Name, Bild und Verifizierung verschwinden vom Gerät, die Person erfährt nichts. Schreibt sie wieder, ist das eine neue Anfrage.
  Dafür bleiben die technischen Schlüssel der Verbindung verschlüsselt auf dem Gerät, sonst ginge diese Nachricht unbemerkt verloren. Wer mein Notfall-Kontakt ist, muss vorher dort mit Passwort entfernt werden.
- **Gelöschte IDs** (N46.5 bis N46.7): eigener Hinweis statt Server-Fehler. In Gruppen hält ein gelöschtes Mitglied die anderen nicht mehr auf.
- **Gruppe verlassen löscht den Verlauf** (N47.2): Bis 1.6 blieb er verschlüsselt, aber unsichtbar in der Gerätedatenbank. Alte Reste werden beim ersten Start entfernt.
- **Gruppenname ändern** (N47.1): Ersteller und Admins. Versionen vor 1.7 zeigen weiter den alten Namen, können ihn aber nicht zurückdrehen.
- **Mehrere Nachrichten auswählen** (N48): weiterleiten oder löschen.
- **Chat-Schloss** (N49, N52.4): eine PIN für alle gesperrten Chats oder eine eigene je Chat. Gespeichert ist nur ein Argon2id-Wert im verschlüsselten Speicher, fünf falsche PINs sperren die App.
  Grenze: Das Schloss schützt die offene App vor fremden Blicken. Es ist keine zweite Verschlüsselung: Wer das App-Passwort kennt, kann die PIN neu setzen.
- **Kontakt auf Zeit** (N50): 1 Tag, 1 Woche oder 1 Monat, dann löscht die App Kontakt und Chat, sobald sie entsperrt ist. Es zählt die Uhr des Geräts.
- **Höchster Schutz** (N51): ein Schalter für die strengsten Einstellungen. Schaltet nichts ein, was von selbst Daten löscht, und stellt beim Ausschalten die vorherigen wieder her.

## Neu in Version 1.6: Notfall-Kontakte, Stiller Hilferuf, Warnungen

Alle neuen Schutzfunktionen sind ab Werk aus. Braucht **Server Version 1.3**.

- **Notfall-Kontakte** (N37, S13): Bis zu fünf beim Treffen geprüfte Kontakte können mit einem Code aus drei Wörtern die ID löschen, auf Wunsch
  nur zu zweit. Aus den Wörtern und einem Zufallswert, den nur der Kontakt hat, entsteht mit Argon2id ein Geheimnis. Der Server kennt davon
  nur SHA-256, lässt fünf Versuche zu und weiß nicht, wer der Kontakt ist. Das Gerät prüft das Geheimnis selbst nach: Der Server allein
  kann kein Gerät leeren (N37.4). Drei Wörter gegen Raten ohne Server: 256³ mal Argon2id, und nur, wenn jemand den Zufallswert **und** die
  Prüfsumme vom Server hat.
- **Stiller Hilferuf** (N38): Ein zweiter Code auf der Sperre schickt eine Nachricht, zu sehen ist nur „Falsches Passwort“. Im Gerätespeicher liegt immer
  ein gleich großes Feld, so sieht man nicht, ob er eingerichtet ist. Grenze: Wer die Netzwerk-Verbindung des Geräts mitschneidet, sieht, dass gesendet wird.
- **Anderer Schlüssel bei einem Kontakt** (N39): war schon immer gesperrt, steht jetzt deutlich im Chat und in der Liste.
- **Warnung bei neuem Gerät** (N20.5, N40): meldet, wenn die ID mit einer Sicherung woanders geöffnet wurde. Zurückholen kann das alte Gerät sie nicht.
- **Falsche Passwörter** (N36.5 bis N36.7): Auf Wunsch leert sich die App nach 10 oder 20 falschen Versuchen. Grenze: Das zählt die App selbst. Wer den
  Speicher des Geräts kopiert, umgeht das Zählen; dagegen schützt das Passwort mit Argon2id.
- **Behobene Schwachstelle** (N41): Speicherte die App genau in dem Augenblick, in dem sie sich sperrte, konnten Kontakte, Namen, Einstellungen und Anmelde-Codes bis zum
  nächsten Entsperren unverschlüsselt im Gerätespeicher liegen. Betroffen waren alle Versionen bis 1.5. Der Chatverlauf und die Schlüssel zum Entschlüsseln waren weiter mit dem Passwort geschützt.
  Beim Notfall-Löschen ist der Speicher jetzt außerdem als Erstes weg.
- **Nachrichten verdecken**, Rundgang, neue Darstellungs-Seite, bessere Lesbarkeit eigener Nachrichten (N36).
- Verschlüsselung, IDs, `vermittler.js` und `sw.js` sind unverändert (`build_app16.py`, `app16.js`, `app16.css`, `englisch16.json`).

## Neu in Server Version 1.3

Zwei Tabellen (`helper_slots`, `helper_fired`) und drei Funktionen (`nk_set`, `nk_check`, `nk_fire`) für die Notfall-Kontakte (S13). Sonst ist nichts geändert.

## Neu in Version 1.5.1: Melden überall, Regeln vorab lesbar (nicht einzeln veröffentlicht, in 1.6 enthalten)

- **Melden** geht für Personen, Gruppen und einzelne Nachrichten (N35.1 bis N35.3). Mit geht nur: Grund, eigener Text, wen man meldet,
  bei Gruppen Name und Kennung der Gruppe. Nachrichten nur, wenn man sie mitschickt; Fotos, Videos, Sprache und Dateien nur als Platzhalter.
  Der Server bleibt unverändert (`report_user`). Bei Gruppen steht als Ziel der Code der Person, die die Gruppe erstellt hat.
- **Nutzungsregeln und Datenschutz** lassen sich vor dem Anlegen einer ID lesen, ohne Verbindung ins Netz (N35.5).
- Verschlüsselung, IDs, Prüfungen, Server und `sw.js` sind unverändert (`build_app151.py`, `app151.js`, `app151.css`, `englisch151.json`).

## Neu in Version 1.5: Dateien, Alles aus dem Chat, Rückgängig, Schriftart

- **Dateien** reisen wie Videos: verschlüsselt in Teilen, jeder Teil mit eigenem Schlüssel. Der Server sieht weder Namen noch Art (N34.1 bis N34.3).
  Höchstens etwa 5 MB, in großen Gruppen weniger. Die Datei bleibt unverändert, darauf weist die App vor dem Senden hin.
- **Rückgängig:** Gelöschtes verschwindet sofort aus dem Speicher und liegt nur 5 Sekunden im Arbeitsspeicher (N34.6).
- **Notfall-Code:** ab 6 Zeichen, Argon2id. Das Feld im Gerätespeicher ist immer gefüllt, so sieht man nicht, ob es einen Code gibt (N34.7).
- **Umzugs-Datei:** 16-stelliger Code und Argon2id wie bei der Sicherung, keine ID im Dateinamen (N34.8). Alte Dateien gehen weiter.
- **Rechner-Tarnung:** kein verräterischer Text mehr auf der Sperre (N34.9). Unbekannte Steuerzeilen werden nie roh angezeigt (N34.4).
- Schriftart wählbar (`schriften15.json`: Nunito, Newsreader, Atkinson Hyperlegible Next, alle SIL Open Font License 1.1) und viele kleine Verbesserungen.

`basis-1.25.txt` hieß bisher `.html`. Als Textdatei lässt sich die alte Fassung nicht mehr als Seite öffnen.

## Neu in Version 1.4.1: Sicherheits-Reparatur

Ein bestätigter Kontakt mit veränderter App konnte mit einer kaputten Gruppen-Einladung die Chatliste abstürzen lassen. Danach
ließ sich die App nicht mehr öffnen. Mitlesen war damit nicht möglich. Behoben in `build_app141.py`, geprüft in N33. Wer schon
ausgesperrt war, kommt mit dieser Version wieder hinein. Sonst ist nichts geändert.

## Neu in Server Version 1.2

`vermittler.js` zählt bei IPv6 pro Anschluss (/64) statt pro Adresse und weist zu große Anfragen ab (V7). Server B begrenzt
Umschläge pro Empfänger-Briefkasten statt in einem gemeinsamen Topf, klingelt bei nicht abgeholter Post seltener und entfernt beim
Löschen einer ID auch den Melder aus Meldungen (S12). Die App bleibt unverändert.

## Neu in Version 1.4 (enthält 1.3): Feinschliff überall

Verschlüsselung, IDs, Prüfungen, Server und `sw.js` sind unverändert. Neu ist das Aussehen fast aller Bildschirme
(`build_app14.py`, `app14.css`, `app14.js`, englische Texte in `englisch14.json`; N32) und aus 1.3 die Suche in den
Einstellungen und das Nachrichten-Menü (`build_app13.py`, `app13.css`, `app13.js`, `schriften13.json`; N30).

Behobene Fehler aus 1.2: PIN und Rechner-Tarnung ließen sich nicht einrichten (N30.1). Beim Aufnehmen standen Plus, Mikrofon
und zwei Senden-Knöpfe gleichzeitig da (N32.3). Lange Namen schoben die Lupe aus dem Bild (N32.4). Beim Weiterleiten stand bei
Gruppen die interne Kennung statt des Namens, und beim Wechsel von Chat zu Chat blieb der Chat kurz leer (N32.7).

## Neu in Version 1.2: neues Aussehen

Verschlüsselung, IDs, Prüfungen und Server sind unverändert. Neu ist das Aussehen (`app12.css`, `app12.js`, eingebaut von
`build_app12.py`) und ein kurzer Info-Text im Profil. Er reist wie Name und Bild verschlüsselt nur an Kontakte und wird beim
Empfänger gekürzt und gesäubert (N29). Die Schriften stecken in der App (`schriften.json`, SIL Open Font License 1.1),
es wird nichts nachgeladen. `notify.ts` schickt an Android-Apps statt eines leeren Klingelns 118 zufällige Bytes ohne Bedeutung,
weil UnifiedPush leere Nachrichten nicht zulässt.

## Neu in Version 1.1.2: neuer Schlüssel für Server B

Nur der öffentliche Schlüssel von Server B wurde ausgetauscht (`gateway_oeffentlich.json`). Verschlüsselung, IDs,
Prüfungen und Funktionen sind unverändert.

## Neu in Version 1.1.1: Nachbauen

Jeder kann die veröffentlichte `index.html` selbst aus dem Quellcode bauen und vergleichen (siehe Abschnitt 6).
Außerdem: Der Support ist mit seinem Fingerabdruck fest in der App eingetragen (N28), die Seite
„Was der Server sieht“ ist auf dem Stand von Server A und B, und ohne WebAssembly (iPhone-Blockierungsmodus)
erklärt die App, warum sie nicht startet, statt mit einer Fehlermeldung abzubrechen.

## Inhalt

| Datei | Was sie belegt |
|---|---|
| `nachbauen.sh` | Baut die App aus dem Quellcode nach und vergleicht mit der veröffentlichten `index.html` („GLEICH“) |
| `basis-1.25.txt`, `build_app.py`, `build_app11.py`, `build_app111.py`, `build_app12.py`, `app12.css`, `app12.js`, `schriften.json`, `build_app13.py`, `app13.css`, `app13.js`, `schriften13.json`, `build_app14.py`, `app14.css`, `app14.js`, `englisch14.json`, `build_app141.py`, `build_app15.py`, `app15.css`, `app15.js`, `build_app151.py`, `app151.css`, `app151.js`, `englisch151.json`, `build_app16.py`, `app16.css`, `app16.js`, `englisch16.json`, `build_app17.py`, `texte17.py`, `app17.css`, `app17.js`, `app17b.js`, `englisch17.json`, `englisch15.json`, `schriften15.json`, `hpke.js`, `gateway_oeffentlich.json` | Quellcode und Bau-Skripte dafür (nur Python, keine Pakete) |
| `pruefsummen.md` | Prüfsumme (SHA-256) jeder veröffentlichten Version zum Vergleichen |
| `signatur_pruefen.py` | Ob `index.html` wirklich vom Entwickler unterschrieben ist |
| `schema.sql` | Der komplette Server: alle Tabellen, Funktionen und Rechte, ohne Daten |
| `pruefungen.sql`, `pruefen.sh` | 87 Prüfungen am Server-Code (S1 bis S13) |
| `server_1_1.sql` | Update eines laufenden Servers von Version 1 auf 1.1 (ergibt genau `schema.sql`, nachgewiesen mit `kontrolle_echter_server.sql`) |
| `server_1_2.sql` | Update eines laufenden Servers von Version 1.1 auf 1.2 (ergibt genau `schema.sql`) |
| `server_1_3.sql` | Update eines laufenden Servers von Version 1.2 auf 1.3 |
| `server_1_4.sql`, `server_1_5.sql` | Updates von 1.3 auf 1.4 und auf 1.5 (ergibt genau `schema.sql`) |
| `server_1_5_aus.sql` | Notfall: schaltet die Eingangs-Sperre aus 1.5 wieder ab |
| `nachweis-n62.py` | Umstieg von 1.7 auf 1.9 und Ablenk-Passwort: `python3 nachweis-n62.py . <index.html 1.7> ../index.html` |
| `app18*`, `app19*`, `texte18.py`, `englisch18.json`, `englisch19.json`, `info18.json`, `emoji18.json`, `emojinamen18.json`, `symbol-96.png`, `symbol-180.png` | Quellcode der Versionen 1.8 und 1.9 |
| `omc19.js`, `omc19.sh` | Verschlüsselungs-Bibliotheken als eine Datei und das Skript, das sie aus den npm-Paketen baut |
| `vermittler.js` | Server A (Cloudflare Worker), ohne Geheimnisse |
| `gateway.ts` | Server B, Eingang (Supabase Edge Function), ohne Geheimnisse |
| `vermittler_nachweis.py` | 25 Prüfungen und Angriffe an Server A und B (V1 bis V7) |
| `testserver.py`, `vermittler_lokal.mjs`, `umschlag.py` | Lokaler Nachbau von Server A und B für die Prüfungen; `umschlag.py` ist eine unabhängige Gegenseite mit pyhpke |
| `kontrolle_echter_server.sql` | Abgleich: läuft auf dem echten Server genau dieser Code? |
| `notify.ts` | Die Funktion für Benachrichtigungen (ohne Inhalt, ohne Absender) |
| `app_nachweis.py` | Prüfungen an der echten App über den echten Server A und B gegen den echten Server-Code (N1 bis N52) |
| `gleichzeitig_nachweis.py` | 8 Prüfungen: Die Grenzen am Server halten auch bei vielen gleichzeitigen Anfragen, auch die Gesamtgrenze über alle Briefkästen (G1 bis G8) |
| `update_nachweis.py` | 13 Prüfungen am Update-Schutz (U1 bis U13) und seine bekannte Lücke (Austausch von `sw.js`) |
| `bericht_*.md`, `bericht_server.txt`, `bericht_gleichzeitig.txt` | Ergebnisse des letzten Laufs |

## Was der Server speichert (alle 22 Tabellen)

| Tabelle | Inhalt |
|---|---|
| `users` | 64-stelliger Code statt ID, öffentlicher Schlüssel, Prüfsumme des Anmelde-Tokens, letzter Nutzungstag, gewählte Löschfrist, oberes Ende der Einmal-Code-Kette |
| `sessions` | Prüfsumme der Sitzung, Code, Ablaufzeit (höchstens 12 Stunden) |
| `inbox` | Empfänger-Code, verschlüsselter Umschlag, Zeitpunkt; gelöscht nach dem Abholen oder nach 30 Tagen |
| `inbox_total` | Eine Zahl: wie viele Bytes alle Umschläge zusammen belegen (für die Gesamtgrenze) |
| `locked_ids` | Gesperrte IDs: Empfänger-Code, Zeitpunkt und Grund. Trägt nur der Betreiber von Hand ein, nach geprüfter Meldung |
| `olm_ids`, `olm_otks`, `pq_keys` | Öffentliche Schlüssel zum Verschlüsseln an diesen Nutzer |
| `pin_vault` | Nur bei PIN-Entsperren: Prüfsummen von PIN und Gerät, verschlüsseltes Geheimnis |
| `helper_slots` | Nur bei Notfall-Kontakten: Zufallskennung, Code des Besitzers, Prüfsumme des Notfall-Codes, wie viele nötig sind, falsche Versuche. Nicht, wer der Kontakt ist |
| `helper_fired` | Nach dem Löschen durch Notfall-Kontakte: Zufallskennung und Geheimnis, damit sich das Gerät leert. Ohne ID, wird nach frühestens 400 Tagen gelöscht |
| `push_subs` | Benachrichtigungs-Adresse des Geräts, Code, Zeit der letzten Benachrichtigung, wie oft seit dem letzten Abholen geklingelt wurde |
| `put_count` | Empfänger-Code, volle Stunde und zwei Zahlen: wie viele kleine und große Umschläge ankamen (Schutz gegen Missbrauch). Nichts zum Absender. Zahlen früherer Stunden werden beim nächsten Umschlag gelöscht |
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

Prüft dasselbe wie der Update-Schutz auf jedem Gerät: Prüfsumme, Unterschrift mit einem der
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
Prüf-Links nur einmal (S7). Grenzen gegen Missbrauch (S8). Löschen entfernt alles (S9). Neu in Version 1.1 (S11): Nur der eigene Eingang mit dem Geheimnis aus dem Tresor wird als Server B erkannt, gefälschte Prüfwerte zählen nicht, Adress-Kopfzeilen werden über den Eingang gar nicht gelesen, Grenzen pro Prüfwert. Neu in Version 1 (S10): Gesamt-Speichergrenze mit genauem Zähler, Grenze auch ohne IP-Angabe, Zeilenschutz auf allen Tabellen, keine alten Funktionen ohne Gerätebindung, neue Tabellen und Funktionen bekommen keine Rechte von selbst.

Die Prüfung läuft wie auf einem frischen Supabase-Projekt: Dort bekommen neue Tabellen und Funktionen in `public` automatisch Rechte für `anon`. `pruefen.sh` stellt das nach, damit S2 zeigt, dass `schema.sql` das wirklich abschaltet.

## 3b. Server A und B prüfen

Braucht zusätzlich Deno und `pip install pyhpke cryptography "psycopg[binary]"`.

```
python3 vermittler_nachweis.py
```

Geprüft wird unter anderem: Server A bekommt nur verschlüsselte, gleich große Bytes (V1). Server B sieht die IP in
keiner Kopfzeile, die IP-Prüfung funktioniert (V2). Direkt an Server B, veränderte Bytes, getarnte und interne
Funktionen, gefälschte Antworten: alles abgewiesen (V3). Grenzen pro Adresse bei A und B (V4). Wartende Abfrage
antwortet sofort bei neuer Post, Umschläge ohne Absender-Prüfwert (V5). Ohne Tresor-Eintrag gilt der strenge Standard (V6).

## 4. App prüfen

Startet die echte App in mehreren Browsern gegen den echten Server-Code (aus `schema.sql`) und
schneidet alles mit, was an den Server geht.

Die Prüfung startet dafür den echten Server A und B lokal (siehe 3b). Getauscht werden in einer Kopie der App nur
die Adresse von Server A und der öffentliche Schlüssel von Server B, weil den echten privaten Schlüssel nur der
Betreiber hat.

```
pip install playwright "psycopg[binary]" cryptography pyhpke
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
Gerät außer dem Nötigsten, auch nicht, mit wem man schreibt (N7). Einmal-Code-Anmeldung (N8). Keine Verbindung zu fremden
Adressen (N9). Wichtige Änderungen fragen nach und bestätigen (N19). Sicherung der ID: ohne Code und Passwort wertlos, enthält keine Chats, meldet das alte Gerät ab und geht nur einmal (N20). Englisch ändert keine Nachrichten (N21). Face ID und Fingerabdruck öffnen nur nach echter Prüfung durch das Gerät, das Passwort bleibt gültig (N22). Gedrückt gehaltene Aufnahmen werden nie ungewollt geschickt (N23). Server A bekommt nur verschlüsselte, gepolsterte Bytes, Server B nie eine Geräte-Adresse, die IP-Prüfung warnt bei falscher Einrichtung, die wartende Abfrage spart Anfragen und Nachrichten kommen trotzdem schnell an (N26). Der Signaturschlüssel eines Kontakts (prüft Einmal- und Quanten-Schlüssel) steckt in Sicherheitsnummer, Prüfcodes und QR-Code: tauscht der Server ihn aus, fällt es beim Prüfen auf (N27). Der fest eingetragene Support-Fingerabdruck macht nur den echten Support geprüft (N28). Info-Text, Foto-Raster, Linie „Neue Nachrichten“ und eingebettete Schriften ohne fremden Server (N29). Notfall-Code löscht alles (N10). Fremde mit veränderter App können niemanden in Gruppen stecken, sich nicht „Support“ nennen und nicht sehen, wann ihre Nachricht geöffnet wurde; Einladungs- und Prüf-Links gehen nur nach Rückfrage (N11). Bearbeiten nur durch den Absender und nur 15 Minuten lang, erneut Gesendetes kommt nie doppelt an, Links öffnen erst nach Rückfrage, Entwürfe bleiben in ihrem Chat (N12). Stumm auf Zeit, Archiv, Merken und mehrere Fotos (N13). Kontakt-Profil, Vorschau und Fotos ansehen (N14). Videos kommen vollständig an, ohne Ort und Gerät aus dem Original (N15). „Schreibt gerade“ nur, wenn beide es wollen (N16). Umfragen und Gruppen-Admins (N17). Angriffe eines Kontakts oder Servers mit veränderter Software: eingeschleuster Code, gefälschte Uhrzeit, Bild-Bomben, falsche Antworten (N18). Update-Schutz gegen veränderte, fremd
unterschriebene, unsignierte und ältere Versionen (U1 bis U6), auch auf einem neuen Gerät oder nach gelöschtem Speicher: dann Sperrseite statt App (U7 bis U9). Große Warnung, wenn `sw.js` ausgetauscht wird (U10). Nebenseiten wie `datenschutz.html` dürfen keine Skripte ausführen, und die gespeicherte App wird bei jedem Start mit der Unterschrift geprüft (U11 bis U13).

## 5. Für den Betreiber: echten Server abgleichen

`kontrolle_echter_server.sql` im Supabase SQL Editor ausführen. Die Abfrage ändert nichts.
Erwartet: „alles gleich“ und bei beiden Schutz-Zeilen „ja“.

## 6. Nachbauen

```
bash nachbauen.sh
```

Baut aus `basis-1.25.txt` (One Message 1.25, Prüfsumme `aaa37b09…`, die letzte veröffentlichte Version vor
dem Neustart als One Message Secret) mit den drei Bau-Skripten die App und vergleicht Byte für Byte mit der
`index.html` im Hauptordner. Erwartet: „GLEICH“. Alle Bauwerte stehen oben im Skript und sind öffentlich.
Grenze: Der Nachbau beginnt bei 1.25; wie 1.25 aus älteren Versionen entstand, belegt er nicht.

## Für den Entwickler: sw.js ändern

Die App kennt die erlaubten Prüfsummen von `sw.js` (Konstante `SW_OK` in `index.html`) und warnt bei jeder anderen.
Reihenfolge deshalb immer: erst eine unterschriebene `index.html` mit der neuen Prüfsumme in `SW_OK` veröffentlichen,
erst danach die neue `sw.js` hochladen.

## Grenzen: was diese Tests nicht belegen

- Keine unabhängige Prüfung von One Message Secret: alle Tests stammen vom Entwickler.
- Die Server-Tests laufen auf einer Kopie aus `schema.sql`. Ob der echte Server genau diesen Code ausführt, zeigt nur `kontrolle_echter_server.sql`.
- Ob bei Cloudflare und Supabase genau `vermittler.js`, `gateway.ts` und `notify.ts` laufen, kann von außen niemand prüfen, nur der Betreiber mit seinem Login. Die App prüft aber bei jedem Start, dass Server B ihre IP nicht sieht, und Server A bekommt nur verschlüsselte Bytes (N26).
- Im Blockierungsmodus des iPhones läuft die Web-App nicht (kein WebAssembly). Sie sagt das, mehr kann sie nicht tun.
- Metadaten: Der Server sieht, an welchen Empfänger-Code wann ein Umschlag welcher Größenstufe geht. Seit Version 1.1 sieht Server B keine IP-Adresse mehr, Server A sieht sie, aber keinen Inhalt. Beide betreibt derzeit derselbe Betreiber: Gegen den Betreiber selbst schützt die Trennung nur, solange er die Protokolle beider Seiten nicht zusammenführt; gegen Angreifer, Datenlecks und Anfragen an nur einen Anbieter schützt sie. Wer beide Seiten gleichzeitig beobachtet, kann über die Uhrzeit raten (kleine zufällige Verzögerung und Tarn-Nachrichten erschweren das). Was Cloudflare und Supabase selbst protokollieren, lässt sich hier nicht belegen. Beim Öffnen lädt das Gerät die App von GitHub; GitHub sieht also, dass eine IP die App nutzt, aber keine ID. Benachrichtigungen laufen über Apple und Google, ohne Inhalt und Absender.
- Ein entsperrtes Gerät, Schadsoftware oder Browser-Erweiterungen können mitlesen. Bildschirmfotos lassen sich nicht verhindern, auch nicht bei Einmal-Fotos.
- Die App liegt direkt unter `onemessagesecretmain.github.io` (eigenes Konto, nur dieses eine Repository). Damit laufen alle Seiten dieser Adresse durch den Update-Schutz; Nebenseiten bekommen keine Skripte. Wer das GitHub-Konto übernimmt, kann aber `sw.js` selbst austauschen (siehe unten).
- Große Umschläge (Fotos) können weiter blockiert werden, wenn jemand den Server über viele Adressen füllt. Textnachrichten gehen dann trotzdem bis zur Gesamtgrenze.
- Der Update-Schutz prüft nur `index.html`, nicht `sw.js` selbst. Wer das GitHub-Konto übernimmt und `sw.js` ohne Schlüssel hochlädt, bringt eine veränderte App beim zweiten Neuladen zum Laufen (nachgestellt, Hinweis in `bericht_update.md`). Ab Version 1.14.2 warnt die geprüfte App vorher groß davor (U10), verhindern kann sie es nicht. Beim allerersten Öffnen vertraut man außerdem einmal der Datei auf GitHub. Ganz schließen lässt sich das erst mit der Store-App.
- Was man beim Melden eines Nutzers freiwillig anhängt und Fehlerberichte gehen unverschlüsselt an den Server.
- Die geprüften Bibliotheken (vodozemac, noble) wurden von Fachfirmen in früheren Versionen geprüft, nicht in der Version in dieser App. Für ML-KEM (noble-post-quantum) und Argon2id (hash-wasm) ist keine fremde Prüfung bekannt.
