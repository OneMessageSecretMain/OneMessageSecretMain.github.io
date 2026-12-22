# onemessagesecret: Nachweis Update-Schutz

Geprüfte sw.js: SHA-256 7a20db3c1e8910e1d4a5e6158b59bcba2ae4151df0c43c15e0ec3d278bfb253a (mit eingesetzten Test-Schlüsseln)

Ergebnis: 13 von 13 bestanden

| Nr | Aussage | Ergebnis |
|---|---|---|
| U1 | Richtig unterschriebene Version wird geladen | bestanden |
| U2 | Veränderte App mit alter Unterschrift: wird NICHT ausgeführt, Warnung erscheint | bestanden |
| U3 | Mit fremdem Schlüssel unterschrieben: wird NICHT ausgeführt | bestanden |
| U4 | Ganz ohne Unterschrift: wird NICHT ausgeführt | bestanden |
| U5 | Echtes Update (neuere Nummer, richtig unterschrieben) wird angeboten und übernommen | bestanden |
| U6 | Ältere, gültig unterschriebene Version wird abgelehnt (kein Zurückdrehen) | bestanden |
| U7 | Neues Handy, Server liefert App ohne Unterschrift: ab dem Schutz wird sie NICHT ausgeführt, Sperrseite | bestanden |
| U8 | Danach wieder richtig unterschrieben: App startet normal | bestanden |
| U9 | Gespeicherte Version gelöscht, veränderte App mit alter Unterschrift: NICHT ausgeführt, Sperrseite | bestanden |
| U11 | Veränderte Nebenseite (Datenschutz) kann die App nicht austauschen: Text sichtbar, aber Skripte laufen dort nicht | bestanden |
| U12 | Wird der Zwischenspeicher direkt verändert, fällt das beim Start auf: geprüfte App statt veränderter | bestanden |
| U13 | Umstieg von der alten sw.js (gespeicherte App noch ohne Unterschrift): wird neu geholt und geprüft, App startet normal | bestanden |
| U10 | Wird sw.js ausgetauscht, warnt die geprüfte App sofort (bevor die veränderte App läuft) | bestanden |

Hinweise (keine Prüfung):

- Grenze: Wird auch sw.js ausgetauscht (Schlüssel entfernt), läuft eine veränderte App ab dem 2. Neuladen.
