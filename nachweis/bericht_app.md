# onemessagesecret: Nachweis App

Geprüfte Datei: index.html, SHA-256 27d15b9dea4e3e6316d167cbdb757fe1a45720e5339e275cb4b4eaa826dc2397

Zeit: 2026-12-29 15:24  
Ergebnis: 200 von 200 bestanden

| Nr | Aussage | Ergebnis |
|---|---|---|
| N24.1 | Strenge CSP: nur Skripte mit bekannter Prüfsumme, kein 'unsafe-inline', kein fremder Server | bestanden |
| N25.1 | Support: alle eingetragenen IDs gelten als offizieller Support, andere nicht; der Knopf ist nur da, wenn es einen gibt | bestanden |
| N1.1 | Die sichtbaren IDs gehen nie an den Server (nur abgeleitete 64-stellige Codes) | bestanden |
| N1.2 | Der Server speichert pro Nutzer nur einen 64-stelligen Code statt der ID | bestanden |
| N2.1 | Ein Fremder kann genau eine Text-Nachricht schicken | bestanden |
| N2.2 | Eine zweite Nachricht an einen unverifizierten Kontakt wird nicht verschickt | bestanden |
| N3.1 | Tauscht der Server beim ersten Kontakt einen Schlüssel aus, schlägt die Verifizierung fehl (kein Grün) | bestanden |
| N3.2 | Ohne bestandene Verifizierung bleibt das Schreiben gesperrt (nach der ersten Nachricht) | bestanden |
| N4.1 | Mit dem echten Code (QR beim Treffen) sind beide Seiten verifiziert | bestanden |
| N4.2 | Nachrichten kommen beim Empfänger lesbar an | bestanden |
| N4.3 | Der Nachrichtentext geht nie im Klartext über das Netz (alle Anfragen mitgeschnitten) | bestanden |
| N4.4 | Alle Umschläge haben eine von vier festen Größen; Texte bis 500 Buchstaben sind von außen gleich groß, längere fallen in die nächste feste Größe | bestanden |
| N4.5 | Umschläge nennen den Absender nicht (weder ID noch Server-Code von A im Umschlag) | bestanden |
| N4.6 | Auf dem Server liegt nichts im Klartext (Briefkasten-Tabelle durchsucht) | bestanden |
| N5.1 | Tauscht der Server später den Schlüssel eines verifizierten Kontakts, benutzt die App weiter den alten | bestanden |
| N5.2 | Passt der Schlüssel nicht mehr zur Verifizierung, sperrt die App das Schreiben (simuliert) | bestanden |
| N6.1 | Selbstlöschende Nachricht verschwindet nach der Zeit auf beiden Geräten | bestanden |
| N6.2 | Einmal-Foto: Der Absender behält das Bild nicht | bestanden |
| N6.3 | Einmal-Foto: Nach dem Ansehen ist das Bild auch beim Empfänger gelöscht | bestanden |
| N7.1 | Nachrichten liegen auf dem Gerät nicht im Klartext (Speicher und Datenbank durchsucht) | bestanden |
| N7.2 | Das Passwort liegt nirgends auf dem Gerät | bestanden |
| N7.3 | Unverschlüsselt sind nur Felder für Sperrbildschirm und Aussehen, alles andere im Tresor | bestanden |
| N7.4 | Kein privater Schlüssel im Klartext auf dem Gerät (kein JWK-Feld d) | bestanden |
| N7.5 | Passwort-Schlüssel mit Argon2id (64 MiB, 3 Durchgänge) | bestanden |
| N7.6 | Auf dem Gerät steht nirgends lesbar, mit wem man schreibt (keine Kontakt-ID in Speicher oder Nachrichten-Datenbank) | bestanden |
| N8.1 | Die App meldet sich mit Einmal-Codes an, jeder Code nur einmal | bestanden |
| N8.2 | Auf dem Server ist für alle Nutzer die Einmal-Code-Kette eingerichtet | bestanden |
| N11.1 | Ein Fremder erfährt nicht, dass oder wann seine erste Nachricht geöffnet wurde (auch nicht mit Selbstlösch-Uhr) | bestanden |
| N11.2 | Ein Fremder kann niemanden in eine Gruppe stecken und so die Grenze von einer Nachricht umgehen | bestanden |
| N11.3 | Ein Fremder kann sich nicht „Support“ nennen, auch nicht mit ähnlichen Zeichen; normale Namen gehen | bestanden |
| N11.4 | Quantenschutz gilt erst als bestätigt, wenn der Kontakt verifiziert ist | bestanden |
| N11.5 | Einladungslink öffnen verrät die eigene ID nicht: erst Rückfrage, bei Abbruch geht nichts raus | bestanden |
| N11.6 | Nach der Zustimmung klappt der Beitritt: Anfrage kommt an, Aufnahme geht, Gruppe erscheint | bestanden |
| N11.7 | Prüf-Link öffnen macht niemanden von allein grün: Rückfrage mit der ID, Abbruch ändert nichts | bestanden |
| N11.8 | Nach der Zustimmung verifiziert der Link beide Seiten; erst jetzt geht die zurückgehaltene Quittung raus | bestanden |
| N11.9 | Ein abgelaufener Prüf-Code vom Treffen macht beim Zeigenden niemanden mehr grün | bestanden |
| N12.1 | Bearbeiten: Der neue Text ersetzt den alten auf beiden Geräten und ist als „bearbeitet“ markiert | bestanden |
| N12.2 | Nach 15 Minuten lässt sich nichts mehr ändern, und niemand kann Nachrichten der anderen Person ändern | bestanden |
| N12.3 | Ein Fremder kann mit „Bearbeiten“ keine zweite Nachricht einschleusen | bestanden |
| N12.4 | Nicht gesendete Nachrichten lassen sich erneut senden und kommen nie doppelt an | bestanden |
| N12.5 | Links öffnen erst nach Rückfrage mit der echten Adresse, ohne Vorschau und ohne Herkunft zu verraten | bestanden |
| N12.6 | Ein angefangener Text bleibt in seinem Chat, landet nie in einem anderen und liegt nur verschlüsselt auf dem Gerät | bestanden |
| N12.7 | Was man während des Sendens weiterschreibt, geht nicht verloren | bestanden |
| N12.8 | Ein Foto wird erst gezeigt und geht nur nach dem Antippen von Senden raus | bestanden |
| N13.1 | Eigene ID steht oben bei den Kontakten und lässt sich kopieren, das Zahnrad öffnet die Einstellungen | bestanden |
| N13.2 | Stumm auf Zeit: gilt sofort und endet von allein | bestanden |
| N13.3 | Archiv: Der Chat ist aus der Liste, Nachrichten kommen trotzdem an und werden angezeigt, zurückholen geht | bestanden |
| N13.4 | Merken bleibt auf dem Gerät: nichts geht an den Kontakt, die Nachricht ist unter „Gemerkt“ und lässt sich öffnen | bestanden |
| N13.5 | Mehrere Fotos auf einmal: erst ansehen, einzelne weglassen, der Rest kommt an | bestanden |
| N14.1 | Kontakt-Profil: Verifizierte Kontakte zeigen eine ruhige Zeile, bei unverifizierten sind die Prüf-Schritte sofort offen | bestanden |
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
| N20.2 | Ohne richtigen Code geht nichts. Mit Datei, Code und Passwort sind ID, Name, Kontakte und Verifizierungen wieder da | bestanden |
| N20.3 | Danach schreiben beide normal weiter, ohne neue Verifizierung, und das alte Gerät ist abgemeldet | bestanden |
| N20.5 | Warnung bei neuem Gerät: Das alte Gerät meldet, dass die ID woanders geöffnet wurde, aber nur einmal. Das neue Gerät meldet nichts | bestanden |
| N20.4 | Dieselbe Sicherung ein zweites Mal: Sie wird abgelehnt und stört das neue Gerät nicht | bestanden |
| N21.1 | Deutsch ist Standard. Auf Englisch ist die ganze App englisch, Nachrichten und Namen bleiben unverändert | bestanden |
| N22.1 | Einschalten braucht das Passwort. Danach öffnet die Gesichts- oder Fingerprüfung die App, gespeichert ist nur ein verschlüsselter Umschlag | bestanden |
| N22.2 | Abgelehnte Verifizierung oder veränderter Umschlag: Die App bleibt zu, das Passwort geht weiter. In die Sicherung kommt der Umschlag nicht | bestanden |
| N26.1 | Server A bekommt von der App nur verschlüsselte, gepolsterte Bytes: keine ID, kein Server-Code, keine Funktion, feste Größen | bestanden |
| N26.2 | Server B hat während des ganzen Tests keine einzige Geräte-Adresse gesehen (nicht in Kopfzeilen, nicht im Inhalt) | bestanden |
| N26.3 | IP-Prüfung beim Start: läuft automatisch, und bei richtiger Einrichtung erscheint keine Warnung | bestanden |
| N26.4 | Ist Server A falsch eingerichtet (Server B sieht die echte IP), zeigt die App sofort eine dauerhafte Warnung | bestanden |
| N26.5 | Wartende Abfrage: eine ruhige App fragt höchstens 8-mal pro Minute ab (ohne Warten etwa 20-mal) und bleibt unter 600 Anfragen pro Stunde | bestanden |
| N26.6 | Trotz Warten beim Server kommen Nachrichten schnell an (unter 5 Sekunden) | bestanden |
| N27.1 | Tauscht der Server nur den Signaturschlüssel aus (für Einmal- und Quanten-Schlüssel), ändern sich Sicherheitsnummer, Prüfcodes und QR-Fingerabdruck: das fällt beim Verifizieren auf | bestanden |
| N27.2 | Die Sicherheitsnummer ist auf beiden Geräten gleich (mit Signaturschlüssel) | bestanden |
| N27.3 | Beim ersten Start von 1.1 werden alte Verifizierungen (ohne Signaturschlüssel) einmal zurückgesetzt, mit Hinweis statt falschem Alarm | bestanden |
| N28.1 | Support-Fingerabdruck: Der Wert aus dem Support-Konto macht den Support beim Kunden automatisch verifiziert, ein falscher Wert nicht | bestanden |
| N28.2 | In der App steht genau der echte Support mit Fingerabdruck | bestanden |
| N23.1 | Halten und Loslassen schickt genau eine Sprachnachricht, Wischen nach links verwirft sie, nach oben oder kurzes Tippen schickt nichts von allein | bestanden |
| N29.1 | Info-Text: Name, Bild und Info kommen beim Kontakt an und werden nur als Text gezeigt; das verschickte Bild bleibt klein (höchstens 400 Punkte) | bestanden |
| N29.2 | Info-Text von fremden Geräten: gekürzt, ohne unsichtbare Zeichen, niemand gibt sich als Support aus, bei Anfragen gar nicht; alte Versionen ohne Info gehen weiter | bestanden |
| N29.3 | Linie „Neue Nachrichten“ steht genau vor der ersten ungelesenen Nachricht und ist beim nächsten Öffnen weg | bestanden |
| N29.4 | Foto-Raster: Drei Fotos liegen als Raster, bleiben aber einzelne Nachrichten; ein Foto mit Reaktion steht für sich | bestanden |
| N29.5 | Die Schriften stecken in der Datei: trotz strenger CSP geladen, ohne Verbindung zu einem Schrift-Server | bestanden |
| N29.6 | Untere Leiste: führt zu Einstellungen, Chats, Kontakten und Profil und ist auf Unterseiten weg | bestanden |
| N30.1 | PIN einrichten geht (war in 1.2 kaputt) und öffnet die App danach | bestanden |
| N30.2 | Suche in den Einstellungen findet Zeilen auf Unterseiten, ohne etwas zu senden | bestanden |
| N32.1 | ID anlegen in zwei Schritten: Name, dann Passwort. Zurück behält den Namen, am Ende steht die eigene ID mit QR-Code da | bestanden |
| N32.2 | Neuer Kontakt: Beide Wege zum Verifizieren stehen da, und bis dahin geht nur eine Nachricht. „Verbunden“ gibt es erst nach dem gegenseitigen Verifizieren | bestanden |
| N32.3 | Beim Aufnehmen sind nur Löschen, Zeit, Tonwelle und Senden zu sehen, danach wieder die normale Schreibleiste | bestanden |
| N32.4 | Langer Name, kleines Gerät, große Schrift: Lupe und grüner Haken bleiben sichtbar | bestanden |
| N32.5 | Neue Gruppe in zwei Schritten: Nur verifizierte oder bestätigte Kontakte kommen hinein | bestanden |
| N32.6 | Gruppenseite: Admin machen kommt beim anderen an, Entfernen fragt vorher nach | bestanden |
| N32.7 | Weiterleiten zeigt den Namen der Gruppe statt der Kennung, und der Wechsel zwischen zwei Chats zeigt sofort die Nachrichten | bestanden |
| N32.8 | Sicherheitsstatus sagt ehrlich, dass eine unabhängige Prüfung fehlt, und nennt unverifizierte Kontakte | bestanden |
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
| N34.8 | Übertragungs-Datei: 16-stelliger Code mit Argon2id wie bei der Sicherung, keine ID im Dateinamen | bestanden |
| N34.9 | Wer früher den getarnten Rechner benutzt hat, sieht das normale Passwort-Feld und kommt mit dem Passwort hinein | bestanden |
| N35.5 | Nutzungsregeln und Datenschutz lassen sich vor dem Anlegen einer ID lesen, ohne Anfrage an den Server; nirgends steht mehr „Testversion“ | bestanden |
| N35.1 | Eine Nachricht melden: Ohne Grund geht es nicht, mit geht genau diese Nachricht und keine andere | bestanden |
| N35.2 | Eine Gruppe melden: Nachrichten gehen nur mit, wenn man es einschaltet. Eigene Gruppen und eigene Nachrichten lassen sich nicht melden | bestanden |
| N35.3 | Eine Person in der Gruppe melden und dabei blockieren | bestanden |
| N35.4 | Kein Netz beim Melden: Die Meldung bleibt mit dem Text stehen, nichts wird blockiert, der zweite Versuch kommt an | bestanden |
| N36.1 | Rundgang nach dem Anlegen: fünf Seiten ohne Abgeschnittenes, Zurück, Überspringen, Zeilen führen ans Ziel, unter Entdecken wieder da | bestanden |
| N36.2 | Darstellung: alle sechs Einstellungen lassen sich im Fenster wählen, die Zeile zeigt den neuen Wert, keine Kacheln mehr | bestanden |
| N36.3 | Eigene Nachrichten sind in jedem Design und jeder Farbe gut lesbar (Kontrast mindestens 4,5) | bestanden |
| N36.4 | Nachrichten verdecken: aus ab Werk, dann unscharf, nur beim Gedrückthalten lesbar, kurzes Tippen öffnet das Menü statt des Links | bestanden |
| N36.5 | Falsche Passwörter: aus ab Werk, warnt ab drei übrigen Versuchen, zählt nach Neustart weiter, Fehler des Geräts zählen nicht, das richtige Passwort setzt zurück | bestanden |
| N36.6 | Beim zehnten falschen Passwort ist das Gerät leer, auch ohne Internet: keine ID, keine Nachrichten im Speicher | bestanden |
| N36.7 | Ist es ausgeschaltet, löscht auch das zwölfte falsche Passwort nichts, und es steht keine Warnung da | bestanden |
| N37.1 | Notfall-Kontakte: aus ab Werk, nur mit beim Treffen verifizierten Kontakten, der Kontakt muss zustimmen, jeder bekommt einen eigenen Code aus drei Wörtern | bestanden |
| N37.2 | Der Code steht nirgends: nicht im offenen Speicher, nicht beim Server, nicht im Netz. Der Server weiß nicht, wer der Notfall-Kontakt ist | bestanden |
| N37.3 | Drei Wörter gehen nie als Nachricht raus. Ein falscher Code löscht nichts und wird gezählt. Bei zwei nötigen Kontakten reicht einer nicht | bestanden |
| N37.4 | Der Server allein kann kein Gerät leeren: Behauptet er nur, ein Kontakt habe gelöscht, bleibt alles da | bestanden |
| N37.5 | Mit dem zweiten Code ist die ID auf dem Server weg, das gesperrte Gerät leert sich beim Start ohne Passwort, der Chat verschwindet auch beim Notfall-Kontakt | bestanden |
| N38.1 | Hilferuf: Der Code darf nicht das Passwort sein, der Kontakt wird vorher bereit gemacht, und dem Speicher sieht man nicht an, ob er eingerichtet ist | bestanden |
| N38.2 | Der Hilfe-Code auf dem Sperrbildschirm: Es steht nur „Falsches Passwort“ da, die App bleibt zu, nichts wird gezählt, und beim Kontakt kommt der Hilferuf an | bestanden |
| N38.3 | Der Hilferuf geht auch während der Wartezeit und kommt nach einem Funkloch noch an. Im Netz ist der Text nie lesbar | bestanden |
| N38.4 | Die Probe ist beim Kontakt als Test zu erkennen. Ausgeschaltet gilt der Code nicht mehr, und der Kontakt vergisst den Schlüssel | bestanden |
| N38.5 | Der Hilfe-Code geht auch auf der PIN-Sperre: Es steht nur „Falsche PIN“ da, nichts wird gezählt | bestanden |
| N39.1 | Anderer Schlüssel bei einem Kontakt: Karte im Chat, Hinweis in Kopfzeile und Liste, Schreiben gesperrt, nichts geht raus. Mit dem richtigen Schlüssel geht es weiter | bestanden |
| N40.1 | Warnung bei neuem Gerät: aus ab Werk, kein Alarm bei fehlendem Internet, sonst ein Fenster mit klaren Schritten | bestanden |
| N40.2 | Ist die App auf dem verlorenen Gerät gerade offen, leert sie sich von selbst | bestanden |
| N42.1 | Zu einfache Passwörter und PINs werden abgelehnt, gute gehen | bestanden |
| N42.2 | Eigene Seite Notfallschutz mit allen fünf Funktionen, „Alle Daten löschen“ steht ganz unten in den Einstellungen | bestanden |
| N42.3 | Notfall-Kontakt entfernen, Fehlversuche, Warnung und längere Sperrzeit brauchen das Passwort. Falsch oder abgebrochen ändert nichts | bestanden |
| N42.4 | Fünf falsche Passwörter in der Abfrage sperren die App. Die Uhr vorzustellen verkürzt die Wartezeit nicht, sie läuft nur bei offener App | bestanden |
| N42.5 | Keine Namen anderer Messenger in der App | bestanden |
| N43.1 | Mit Notfall-Kontakt öffnet sich die App ohne Internet nicht, auch mit richtigem Passwort. Fehlversuche zählen weiter, mit Internet geht es wieder | bestanden |
| N43.2 | Ist die offene App fünf Minuten ohne Verbindung, sperrt sie sich | bestanden |
| N44.1 | Sperren bei Inaktivität: Hinweis 10 Sekunden vorher, Antippen hält die App offen, sonst sperrt sie sich | bestanden |
| N45.1 | Chats bei allen Kontakten löschen: aus ab Werk, danach kennen die Kontakte nur Prüfwerte. Eine Lüge des Servers löscht nichts, eine echte Löschung entfernt den Chat überall | bestanden |
| N46.1 | Kontakt löschen: Chat, Name und Verifizierung sind vom Gerät weg, der Kontakt steht in keiner Liste. Ein Notfall-Kontakt muss zuerst dort entfernt werden | bestanden |
| N46.2 | Schreibt die gelöschte Person weiter, erscheint das als neue Anfrage ohne Namen und Bild. Sie erfährt nichts, auch nicht durch Haken | bestanden |
| N46.3 | Anfrage ablehnen entfernt sie still, die nächste Nachricht ist wieder eine Anfrage. Nach Annehmen und neuem Verifizieren läuft der Chat in beide Richtungen, Name und Quantenschutz sind wieder da | bestanden |
| N46.4 | Löschen und blockieren: Es kommt nichts mehr an, die ID steht unter Blockierte Kontakte | bestanden |
| N46.5 | Hat jemand seine ID gelöscht, sagt der Chat das mit einer Karte, ohne Server-Fehler. Schreiben geht nicht mehr, der Verlauf bleibt | bestanden |
| N46.6 | Gruppe mit einem gelöschten Mitglied: Nachrichten gehen an die anderen und gelten als gesendet, das Mitglied ist als gelöscht gekennzeichnet | bestanden |
| N47.1 | Gruppenname ändern: kommt bei allen an, auch in der Kopfzeile. Eine ältere Version stellt ihn nicht zurück, Mitglieder ohne Admin-Recht können ihn nicht ändern | bestanden |
| N47.2 | Gruppe verlassen geht auch mit gelöschtem Mitglied und löscht den Verlauf aus der Datenbank, alte Reste ebenso. Andere Chats bleiben | bestanden |
| N46.7 | Kontakt mit gelöschter ID lässt sich aus der Karte heraus löschen | bestanden |
| N48.1 | Mehrere auswählen: über das Nachrichten-Menü, Tippen auf die Nachricht wählt aus statt das Menü zu öffnen, Alle an und ab, die Zurück-Taste beendet es | bestanden |
| N48.2 | Mehrere weiterleiten in der richtigen Reihenfolge. Löschen nur bei mir mit Rückgängig, nur eigene Nachrichten auch für alle | bestanden |
| N49.1 | Chat sperren: verschwindet aus Liste, Suche und Vorschau, es bleibt nur „Gesperrte Chats“ mit Anzahl. Zu einfache PINs werden abgelehnt, die PIN steht nirgends im Klartext | bestanden |
| N49.2 | Eigene PINs: jede öffnet nur ihren Chat, das Fenster nennt keinen Namen, doppelte PINs gehen nicht. Nach dem Verlassen ist der Chat wieder zu, auch von anderen Stellen aus | bestanden |
| N49.3 | PIN vergessen und Wechsel auf eine PIN für alle gehen nur mit dem App-Passwort. Danach öffnet eine PIN alle gesperrten Chats, die alten gelten nicht mehr | bestanden |
| N49.4 | Sperre aufheben braucht das Passwort, das Schloss übersteht einen Neustart, fünf falsche PINs sperren die ganze App | bestanden |
| N50.1 | Kontakt auf Zeit: Frist wählbar, der Chat zeigt den Rest an, nach Ablauf sind Kontakt und Chat weg. Schreibt die Person danach, ist es eine Anfrage | bestanden |
| N51.1 | Höchster Schutz stellt alles auf einmal ein, schaltet nichts ein, was von selbst löscht, und stellt beim Ausschalten mit Passwort die vorherigen Einstellungen wieder her | bestanden |
| N52.1 | Löscht ein Notfall-Kontakt mich, sagt seine App das vorher und ich werde informiert. Es bleibt kein toter Notfall-Platz zurück | bestanden |
| N52.2 | In einer gemeinsamen Gruppe schreiben beide nach dem Löschen des Kontakts normal weiter | bestanden |
| N52.3 | Ein stiller Hilferuf kommt auch von jemandem an, dessen Kontakt ich gelöscht habe | bestanden |
| N52.4 | Ein geöffneter gesperrter Chat schließt sich, sobald die App in den Hintergrund geht. Mit der Gruppe verschwindet auch ihre Sperre | bestanden |
| N53.1 | Der Verifizierungs-Code hat 30 zufällige Ziffern, jeder neue ist ein anderer, und er gilt 24 Stunden | bestanden |
| N53.2 | Code und Prüf-Link lassen sich nicht in den Chat schicken, und vor der Verifizierung geht nur die eine erlaubte Text-Nachricht raus | bestanden |
| N53.3 | Ein falscher Code verifiziert niemanden. Der richtige verifiziert beide auf einmal, danach geht der Chat | bestanden |
| N53.4 | Der Code geht nie über die Server, auch nicht als Teil, und liegt danach nicht mehr auf dem Gerät | bestanden |
| N53.5 | Ein benutzter Code gilt kein zweites Mal | bestanden |
| N53.6 | Nach fünf falschen Eingaben ist der Code ungültig, auch der richtige geht dann nicht mehr | bestanden |
| N53.7 | Hat jemand die Schlüssel ausgetauscht, passt auch der richtige Code nicht, und niemand wird verifiziert | bestanden |
| N54.1 | Einmal-Foto: Schon beim Öffnen ist es gelöscht. Neu laden mitten beim Ansehen zeigt es nicht noch einmal | bestanden |
| N54.2 | Einmal-Video: ohne Vorschaubild im Chat, einmal abspielbar, beim Öffnen sind die Daten schon gelöscht, danach nicht mehr antippbar | bestanden |
| N54.3 | Der Absender sieht, dass es geöffnet wurde, und hat selbst keine Kopie | bestanden |
| N55.1 | Reaktion mit jedem Emoji: Suche findet es, es kommt an und steht unter „Zuletzt verwendet“ | bestanden |
| N55.2 | Als Reaktion zählt nur ein einzelnes Emoji, keine Texte und keine Zeichen der App | bestanden |
| N55.3 | Foto zuschneiden auf 1:1 macht es wirklich quadratisch, und genau dieses Bild geht raus | bestanden |
| N55.4 | Aufnahme anhalten, anhören, weiter aufnehmen, senden: Die Pause zählt nicht mit, und es kommt genau die Fassung an, die man anhören konnte | bestanden |
| N55.5 | „Stimme verstellen“ ist bei neuen IDs aus | bestanden |
| N56.1 | Gesperrte ID: Die App sagt es deutlich, der Verlauf bleibt lesbar, senden geht nicht mehr | bestanden |
| N56.2 | Nach dem Entsperren geht alles wieder, ohne neu anzufangen | bestanden |
| N57.1 | Höchster Schutz in sechs Schritten: Danach sind alle Einstellungen dafür an, Selbstlöschen bleibt aus, solange man es nicht wählt | bestanden |
| N57.2 | Alle Erklärseiten zum Notfallschutz öffnen sich mit Schritten und „Gut zu wissen“ | bestanden |
| N58.1 | Eigene Nachrichten sind in allen Farben und Designs gut lesbar (Kontrast mindestens 4,5) | bestanden |
| N58.2 | Bei 320 Punkten Breite und Schrift 130 % ragt auf keiner Einstellungsseite etwas aus dem Bild | bestanden |
| N58.3 | Der Rechner kommt nirgends mehr vor, und es steht überall 1.9 | bestanden |
| N58.4 | Auch die Suche in den Einstellungen kennt ihn nicht mehr, dafür das Ablenk-Passwort | bestanden |
| N59.1 | Ist der Update-Schutz verändert, sperrt sich die ganze App hinter einem Hinweis | bestanden |
| N60.1 | Neue Nachrichten sind in der Chatliste gezählt und hervorgehoben, nach dem Lesen nicht mehr | bestanden |
| N10.1 | Mit falschem Passwort bleibt die App gesperrt | bestanden |
| N10.2 | Der Notfall-Code löscht alles auf dem Gerät (Speicher und Nachrichten-Datenbank) | bestanden |
| N41.1 | Speichert die App genau beim Sperren, bleibt alles verschlüsselt. Beim Notfall-Löschen ist der Speicher sofort leer und bleibt es | bestanden |
| N0.1 | Keine Programmfehler im Browser während des Tests | bestanden |

Hinweise (keine Prüfung):

- Gratis-Grenzen: Eine offene, ruhige App macht 7 Anfragen in 60 s, also etwa 420 pro Stunde (davon 7 Abrufe). Cloudflare: 100.000 pro Tag; Supabase: 500.000 Aufrufe pro Monat = etwa 16.600 pro Tag -> etwa 39 Stunden offene App pro Tag für alle zusammen.
