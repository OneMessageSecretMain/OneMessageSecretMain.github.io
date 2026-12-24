# onemessagesecret: Nachweis App

Geprüfte Datei: index.html, SHA-256 2c606b60c8868984d1912ff821efeb42bf243c82ed8f0b3681c9e23f8c9d5c7b

Zeit: 2026-12-24 22:32  
Ergebnis: 118 von 118 bestanden

| Nr | Aussage | Ergebnis |
|---|---|---|
| N24.1 | Strenge CSP: nur Skripte mit bekannter Prüfsumme, kein 'unsafe-inline', kein fremder Server | bestanden |
| N25.1 | Kundendienst: alle eingetragenen IDs gelten als offizieller Kundendienst, andere nicht; der Knopf ist nur da, wenn es einen gibt | bestanden |
| N1.1 | Die sichtbaren IDs gehen nie an den Server (nur abgeleitete 64-stellige Codes) | bestanden |
| N1.2 | Der Server speichert pro Nutzer nur einen 64-stelligen Code statt der ID | bestanden |
| N2.1 | Ein Fremder kann genau eine Text-Nachricht schicken | bestanden |
| N2.2 | Eine zweite Nachricht an einen ungeprüften Kontakt wird nicht verschickt | bestanden |
| N3.1 | Tauscht der Server beim ersten Kontakt einen Schlüssel aus, schlägt die Prüfung fehl (kein Grün) | bestanden |
| N3.2 | Ohne bestandene Prüfung bleibt das Schreiben gesperrt (nach der ersten Nachricht) | bestanden |
| N4.1 | Mit dem echten Code (QR beim Treffen) sind beide Seiten geprüft | bestanden |
| N4.2 | Nachrichten kommen beim Empfänger lesbar an | bestanden |
| N4.3 | Der Nachrichtentext geht nie im Klartext über das Netz (alle Anfragen mitgeschnitten) | bestanden |
| N4.4 | Alle Umschläge haben eine von vier festen Größen; Texte bis 500 Buchstaben sind von außen gleich groß, längere fallen in die nächste feste Größe | bestanden |
| N4.5 | Umschläge nennen den Absender nicht (weder ID noch Server-Code von A im Umschlag) | bestanden |
| N4.6 | Auf dem Server liegt nichts im Klartext (Briefkasten-Tabelle durchsucht) | bestanden |
| N5.1 | Tauscht der Server später den Schlüssel eines geprüften Kontakts, benutzt die App weiter den alten | bestanden |
| N5.2 | Passt der Schlüssel nicht mehr zur Prüfung, sperrt die App das Schreiben (simuliert) | bestanden |
| N6.1 | Selbstlöschende Nachricht verschwindet nach der Zeit auf beiden Handys | bestanden |
| N6.2 | Einmal-Foto: Der Absender behält das Bild nicht | bestanden |
| N6.3 | Einmal-Foto: Nach dem Ansehen ist das Bild auch beim Empfänger gelöscht | bestanden |
| N7.1 | Nachrichten liegen auf dem Handy nicht im Klartext (Speicher und Datenbank durchsucht) | bestanden |
| N7.2 | Das Passwort liegt nirgends auf dem Handy | bestanden |
| N7.3 | Unverschlüsselt sind nur Felder für Sperrbildschirm und Aussehen, alles andere im Tresor | bestanden |
| N7.4 | Kein privater Schlüssel im Klartext auf dem Handy (kein JWK-Feld d) | bestanden |
| N7.5 | Passwort-Schlüssel mit Argon2id (64 MiB, 3 Durchgänge) | bestanden |
| N7.6 | Auf dem Handy steht nirgends lesbar, mit wem man schreibt (keine Kontakt-ID in Speicher oder Nachrichten-Datenbank) | bestanden |
| N8.1 | Die App meldet sich mit Einmal-Codes an, jeder Code nur einmal | bestanden |
| N8.2 | Auf dem Server ist für alle Nutzer die Einmal-Code-Kette eingerichtet | bestanden |
| N11.1 | Ein Fremder erfährt nicht, dass oder wann seine erste Nachricht geöffnet wurde (auch nicht mit Selbstlösch-Uhr) | bestanden |
| N11.2 | Ein Fremder kann niemanden in eine Gruppe stecken und so die Grenze von einer Nachricht umgehen | bestanden |
| N11.3 | Ein Fremder kann sich nicht „Kundendienst“ nennen, auch nicht mit ähnlichen Zeichen; normale Namen gehen | bestanden |
| N11.4 | Quantenschutz gilt erst als bestätigt, wenn der Kontakt geprüft ist | bestanden |
| N11.5 | Einladungslink öffnen verrät die eigene ID nicht: erst Rückfrage, bei Abbruch geht nichts raus | bestanden |
| N11.6 | Nach der Zustimmung klappt der Beitritt: Anfrage kommt an, Aufnahme geht, Gruppe erscheint | bestanden |
| N11.7 | Prüf-Link öffnen macht niemanden von allein grün: Rückfrage mit der ID, Abbruch ändert nichts | bestanden |
| N11.8 | Nach der Zustimmung prüft der Link beide Seiten; erst jetzt geht die zurückgehaltene Quittung raus | bestanden |
| N11.9 | Ein abgelaufener Prüf-Code vom Treffen macht beim Zeigenden niemanden mehr grün | bestanden |
| N12.1 | Bearbeiten: Der neue Text ersetzt den alten auf beiden Geräten und ist als „bearbeitet“ markiert | bestanden |
| N12.2 | Nach 15 Minuten lässt sich nichts mehr ändern, und niemand kann Nachrichten der anderen Person ändern | bestanden |
| N12.3 | Ein Fremder kann mit „Bearbeiten“ keine zweite Nachricht einschleusen | bestanden |
| N12.4 | Nicht gesendete Nachrichten lassen sich erneut senden und kommen nie doppelt an | bestanden |
| N12.5 | Links öffnen erst nach Rückfrage mit der echten Adresse, ohne Vorschau und ohne Herkunft zu verraten | bestanden |
| N12.6 | Ein angefangener Text bleibt in seinem Chat, landet nie in einem anderen und liegt nur verschlüsselt auf dem Handy | bestanden |
| N12.7 | Was man während des Sendens weiterschreibt, geht nicht verloren | bestanden |
| N12.8 | Ein Foto wird erst gezeigt und geht nur nach dem Antippen von Senden raus | bestanden |
| N13.1 | Eigene ID steht oben bei den Kontakten und lässt sich kopieren, das Zahnrad öffnet die Einstellungen | bestanden |
| N13.2 | Stumm auf Zeit: gilt sofort und endet von allein | bestanden |
| N13.3 | Archiv: Der Chat ist aus der Liste, Nachrichten kommen trotzdem an und werden angezeigt, zurückholen geht | bestanden |
| N13.4 | Merken bleibt auf dem Handy: nichts geht an den Kontakt, die Nachricht ist unter „Gemerkt“ und lässt sich öffnen | bestanden |
| N13.5 | Mehrere Fotos auf einmal: erst ansehen, einzelne weglassen, der Rest kommt an | bestanden |
| N14.1 | Kontakt-Profil: Geprüfte Kontakte zeigen eine ruhige Zeile, bei ungeprüften sind die Prüf-Schritte sofort offen | bestanden |
| N14.2 | Die Vorschau in Darstellung ändert sich sofort mit | bestanden |
| N14.3 | Fotos: wischen, zoomen und durch Ziehen schließen geht; Speichern warnt vorher, und der Dateiname verrät nichts | bestanden |
| N15.1 | Ein Video kommt vollständig an und lässt sich abspielen; unterwegs sieht es aus wie andere große Umschläge | bestanden |
| N15.2 | Das Video wird neu gezeichnet: Ort, Gerät und Dateiname aus dem Original gehen nicht mit | bestanden |
| N15.3 | Gelöschte Videos sind ganz weg, Fremde können keine Teile ablegen, veränderte Videos werden verworfen | bestanden |
| N16.1 | „Schreibt gerade“ ist von Anfang an aus, klappt nur, wenn es beide einschalten, und verschwindet von allein | bestanden |
| N17.1 | Umfrage: Alle sehen dieselben Stimmen, umentscheiden geht, doppelt abstimmen nicht | bestanden |
| N17.2 | Nur der Ersteller ernennt Admins; Admins dürfen ändern, andere und ehemalige Admins nicht | bestanden |
| N18.1 | Eingeschleuster Code in Text, Name, Karte, Bild, Umfrage, Video, Gruppe läuft nie, und kaputte Nachrichten halten nichts auf | bestanden |
| N18.2 | Mit gefälschter Uhrzeit lässt sich eine Nachricht nach Tagen nicht mehr ändern | bestanden |
| N18.3 | Prüf-Links aus dem Chat werden immer abgelehnt, auch über den kurzen Link | bestanden |
| N18.4 | Winziges Bild mit riesigen Maßen wird nicht gezeichnet, normale Bilder schon; überlange Texte werden gekürzt | bestanden |
| N18.5 | Ein bösartiger Server kann die App nicht übernehmen, keine Schlüssel austauschen und nichts ohne Rückfrage löschen; danach geht alles normal weiter | bestanden |
| N9.1 | Die App hat während des ganzen Tests keine andere Adresse kontaktiert (kein Tracking, keine Werbung) | bestanden |
| N9.2 | Die Sicherheitsregel der Seite (CSP) blockiert Verbindungen zu fremden Adressen | bestanden |
| N19.1 | Name beim Anlegen geht, gesperrte Namen nicht, und vor dem Bestätigen erfährt ihn niemand. Eine Anfrage zeigt nur Annehmen und Blockieren | bestanden |
| N19.2 | Wichtige Änderungen fragen vorher nach und zeigen danach einen Haken | bestanden |
| N19.3 | Nach dem Ändern öffnet nur noch das neue Passwort | bestanden |
| N20.1 | Die Sicherung braucht das Passwort, verrät von außen nichts und enthält weder Chats noch laufende Sitzungen | bestanden |
| N20.2 | Ohne richtigen Code geht nichts. Mit Datei, Code und Passwort sind ID, Name, Kontakte und Prüfungen wieder da | bestanden |
| N20.3 | Danach schreiben beide normal weiter, ohne neue Prüfung, und das alte Handy ist abgemeldet | bestanden |
| N20.4 | Dieselbe Sicherung ein zweites Mal: Sie wird abgelehnt und stört das neue Handy nicht | bestanden |
| N21.1 | Deutsch ist Standard. Auf Englisch ist die ganze App englisch, Nachrichten und Namen bleiben unverändert | bestanden |
| N22.1 | Einschalten braucht das Passwort. Danach öffnet die Gesichts- oder Fingerprüfung die App, gespeichert ist nur ein verschlüsselter Umschlag | bestanden |
| N22.2 | Abgelehnte Prüfung oder veränderter Umschlag: Die App bleibt zu, das Passwort geht weiter. In die Sicherung kommt der Umschlag nicht | bestanden |
| N26.1 | Server A bekommt von der App nur verschlüsselte, gepolsterte Bytes: keine ID, kein Server-Code, keine Funktion, feste Größen | bestanden |
| N26.2 | Server B hat während des ganzen Tests keine einzige Handy-Adresse gesehen (nicht in Kopfzeilen, nicht im Inhalt) | bestanden |
| N26.3 | IP-Prüfung beim Start: läuft automatisch, und bei richtiger Einrichtung erscheint keine Warnung | bestanden |
| N26.4 | Ist Server A falsch eingerichtet (Server B sieht die echte IP), zeigt die App sofort eine dauerhafte Warnung | bestanden |
| N26.5 | Wartende Abfrage: eine ruhige App fragt höchstens 8-mal pro Minute ab (ohne Warten etwa 20-mal) und bleibt unter 600 Anfragen pro Stunde | bestanden |
| N26.6 | Trotz Warten beim Server kommen Nachrichten schnell an (unter 5 Sekunden) | bestanden |
| N27.1 | Tauscht der Server nur den Signaturschlüssel aus (für Einmal- und Quanten-Schlüssel), ändern sich Sicherheitsnummer, Prüfcodes und QR-Fingerabdruck: das fällt beim Prüfen auf | bestanden |
| N27.2 | Die Sicherheitsnummer ist auf beiden Handys gleich (mit Signaturschlüssel) | bestanden |
| N27.3 | Beim ersten Start von 1.1 werden alte Prüfungen (ohne Signaturschlüssel) einmal zurückgesetzt, mit Hinweis statt falschem Alarm | bestanden |
| N28.1 | Kundendienst-Fingerabdruck: Der Wert aus dem Kundendienst-Konto macht den Kundendienst beim Kunden automatisch geprüft, ein falscher Wert nicht | bestanden |
| N28.2 | In der App steht genau der echte Kundendienst mit Fingerabdruck | bestanden |
| N23.1 | Halten und Loslassen schickt genau eine Sprachnachricht, Wischen nach links verwirft sie, nach oben oder kurzes Tippen schickt nichts von allein | bestanden |
| N29.1 | Info-Text: Name, Bild und Info kommen beim Kontakt an und werden nur als Text gezeigt; das verschickte Bild bleibt klein (höchstens 400 Punkte) | bestanden |
| N29.2 | Info-Text von fremden Geräten: gekürzt, ohne unsichtbare Zeichen, niemand gibt sich als Kundendienst aus, bei Anfragen gar nicht; alte Versionen ohne Info gehen weiter | bestanden |
| N29.3 | Linie „Neue Nachrichten“ steht genau vor der ersten ungelesenen Nachricht und ist beim nächsten Öffnen weg | bestanden |
| N29.4 | Foto-Raster: Drei Fotos liegen als Raster, bleiben aber einzelne Nachrichten; ein Foto mit Reaktion steht für sich | bestanden |
| N29.5 | Die Schriften stecken in der Datei: trotz strenger CSP geladen, ohne Verbindung zu einem Schrift-Server | bestanden |
| N29.6 | Untere Leiste: führt zu Einstellungen, Chats, Kontakten und Profil und ist auf Unterseiten weg | bestanden |
| N30.1 | PIN einrichten geht (war in 1.2 kaputt) und öffnet die App danach | bestanden |
| N30.2 | Suche in den Einstellungen findet Zeilen auf Unterseiten, ohne etwas zu senden | bestanden |
| N32.1 | ID anlegen in zwei Schritten: Name, dann Passwort. Zurück behält den Namen, am Ende steht die eigene ID mit QR-Code da | bestanden |
| N32.2 | Neuer Kontakt: Beide Wege zum Prüfen stehen da, und bis dahin geht nur eine Nachricht. „Verbunden“ gibt es erst nach dem gegenseitigen Prüfen | bestanden |
| N32.3 | Beim Aufnehmen sind nur Löschen, Zeit, Tonwelle und Senden zu sehen, danach wieder die normale Schreibleiste | bestanden |
| N32.4 | Langer Name, kleines Handy, große Schrift: Lupe und grüner Haken bleiben sichtbar | bestanden |
| N32.5 | Neue Gruppe in zwei Schritten: Nur geprüfte oder bestätigte Kontakte kommen hinein | bestanden |
| N32.6 | Gruppenseite: Admin machen kommt beim anderen an, Entfernen fragt vorher nach | bestanden |
| N32.7 | Weiterleiten zeigt den Namen der Gruppe statt der Kennung, und der Wechsel zwischen zwei Chats zeigt sofort die Nachrichten | bestanden |
| N32.8 | Sicherheitsstatus sagt ehrlich, dass eine unabhängige Prüfung fehlt, und nennt ungeprüfte Kontakte | bestanden |
| N32.9 | Escape und Zurück schließen immer nur das oberste Fenster | bestanden |
| N33.1 | Eine kaputte Gruppen-Einladung von einem bestätigten Kontakt wird verworfen, die Chatliste und echte Gruppen gehen weiter | bestanden |
| N33.2 | Wer mit Version 1.4 schon ausgesperrt war, kommt mit 1.4.1 wieder in seine App | bestanden |
| N34.1 | Eine Datei kommt vollständig und unverändert mit ihrem Namen an | bestanden |
| N34.2 | Der Server sieht weder Namen noch Art noch Inhalt der Datei, nur Umschläge in den festen Größen | bestanden |
| N34.3 | Dateinamen werden gesäubert (keine Ordner, keine unsichtbaren oder umdrehenden Zeichen), kaputte Angaben verworfen | bestanden |
| N34.4 | Unbekannte Steuerzeilen zeigt die App nie roh an | bestanden |
| N34.5 | Alles aus dem Chat zeigt die Datei nach Monat, Zurück schließt nur diese Seite | bestanden |
| N34.6 | Gelöscht wird sofort wirklich, Rückgängig holt alles samt Datei zurück, nach 5 Sekunden ist auch der Zwischenspeicher leer | bestanden |
| N34.7 | Dem Gerätespeicher sieht man nicht an, ob es einen Notfall-Code gibt: Das Feld ist immer gefüllt | bestanden |
| N34.8 | Umzugs-Datei: 16-stelliger Code mit Argon2id wie bei der Sicherung, keine ID im Dateinamen | bestanden |
| N34.9 | Getarnt als Rechner steht nichts da, was die App verrät | bestanden |
| N10.1 | Mit falschem Passwort bleibt die App gesperrt | bestanden |
| N10.2 | Der Notfall-Code löscht alles auf dem Handy (Speicher und Nachrichten-Datenbank) | bestanden |
| N0.1 | Keine Programmfehler im Browser während des Tests | bestanden |

Hinweise (keine Prüfung):

- Gratis-Grenzen: Eine offene, ruhige App macht 8 Anfragen in 60 s, also etwa 480 pro Stunde (davon 8 Abrufe). Cloudflare: 100.000 pro Tag; Supabase: 500.000 Aufrufe pro Monat = etwa 16.600 pro Tag -> etwa 34 Stunden offene App pro Tag für alle zusammen.
