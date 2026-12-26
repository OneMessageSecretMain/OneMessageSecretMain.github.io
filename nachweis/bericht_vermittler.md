# Nachweis Server A (Vermittler) und Server B (Eingang), Version 1.2

Erzeugt mit vermittler_nachweis.py am 26.12.2026 13:20.

**Ergebnis: 25 von 25 bestanden**

| Nr | Prüfung | Ergebnis |
|---|---|---|
| V1.1 | Der Weg App -> Server A -> Server B -> Datenbank funktioniert (neue ID anlegen, Schlüssel abrufen) | bestanden |
| V1.2 | Server A bekommt nur verschlüsselte Bytes: keine ID, kein Schlüssel, kein Funktionsname im Klartext | bestanden |
| V1.3 | Größen sind gepolstert: kleine Anfragen sind alle gleich groß (Kopf + 1 KB) | bestanden |
| V2.1 | Server B (Supabase) bekommt die IP-Adresse des Handys in keiner einzigen Kopfzeile und in keinem Inhalt | bestanden |
| V2.2 | IP-Prüfung: Server B meldet, welche Adressen bei ihm ankommen; die echte ist nicht dabei, das Handy bekommt seine eigene zum Vergleich | bestanden |
| V2.3 | Server B bekommt für Anmeldung und neue IDs nur einen Prüfwert von Server A, nicht die IP | bestanden |
| V2.4 | Für Lesen und Umschläge abgeben bekommt Server B gar keinen Prüfwert (kann Absender nicht gruppieren) | bestanden |
| V3.1 | Direkt an Server B ohne Server A: abgewiesen (ohne Geheimnis, falsches, fast richtiges) | bestanden |
| V3.2 | Ein verändertes Byte in der Anfrage: Server B lehnt ab, die Datenbank wird nicht gefragt | bestanden |
| V3.3 | Anfrage für einen anderen Schlüssel: abgelehnt | bestanden |
| V3.4 | Neue ID als harmloses Lesen getarnt (um die Grenze zu umgehen): abgelehnt, keine ID angelegt | bestanden |
| V3.5 | Interne und unbekannte Funktionen sind über den Eingang nicht aufrufbar (11 Versuche) | bestanden |
| V3.6 | Unsinniger Inhalt (Liste statt Angaben): sauber abgelehnt | bestanden |
| V3.7 | Eine unterwegs veränderte Antwort erkennt die App sofort (Server A kann keine Antworten fälschen) | bestanden |
| V3.8 | Server A nimmt im Browser nur Anfragen von der eigenen App-Seite an | bestanden |
| V4.1 | Grenze pro Adresse bei Server B: 5 neue IDs pro Stunde, danach abgelehnt | bestanden |
| V4.2 | Grenze pro Adresse bei Server A: mehr als 10 Neuanmelde-Anfragen pro Minute werden schon dort gestoppt | bestanden |
| V4.3 | Eine andere Adresse ist davon nicht betroffen | bestanden |
| V4.4 | Server B speichert nur Prüfwerte: verschiedene Adressen ergeben verschiedene Werte, keine IP in der Datenbank | bestanden |
| V5.1 | Leerer Briefkasten: Server B wartet (Test: 6 s) und fragt intern nach, die App macht dabei nur 1 Anfrage | bestanden |
| V5.2 | Kommt während des Wartens Post, antwortet Server B sofort (unter 2 Sekunden nach dem Einwerfen) | bestanden |
| V5.3 | Umschläge abgeben: Server B zählt nur pro Empfänger-Briefkasten, kein Wert zum Absender | bestanden |
| V7.1 | IPv6: Alle Adressen eines Anschlusses (/64) teilen sich eine Grenze, andere Anschlüsse sind nicht betroffen | bestanden |
| V7.2 | Zu große Anfragen weist Server A sofort ab, der größte echte Umschlag der App passt | bestanden |
| V6.1 | Fehlt der Tresor-Eintrag, wird der Prüfwert von Server A nicht anerkannt: alle Handys teilen sich einen strengen Topf (sicherer Standard) | bestanden |
