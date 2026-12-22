# One Message Secret: Prüfsummen der veröffentlichten Versionen

Jede Version der App ist eine einzige Datei, `index.html`. Ihre SHA-256-Prüfsumme steht hier
und in der App unter **Einstellungen > Sicherheitsstatus > Fingerabdruck dieser App-Version**.
Stimmen beide überein, hast du genau die veröffentlichte Datei. Die Unterschrift dazu steht in `index.sig`
und lässt sich mit `signatur_pruefen.py` prüfen.

| Version | Build | SHA-256 von index.html | Veröffentlicht |
|---|---|---|---|
| 1.0 | 1 | `5b0a8f590dcc6afd25e7e384a07e4f3998d88452ba60f24c0efe0eaf1db00c66` | 12/2026 |
