# One Message Secret: Prüfsummen der veröffentlichten Versionen

Jede Version der App ist eine einzige Datei, `index.html`. Ihre SHA-256-Prüfsumme steht hier
und in der App unter **Einstellungen > Sicherheitsstatus > Fingerabdruck dieser App-Version**.
Stimmen beide überein, hast du genau die veröffentlichte Datei. Die Unterschrift dazu steht in `index.sig`
und lässt sich mit `signatur_pruefen.py` prüfen.

| Version | Build | SHA-256 von index.html | Veröffentlicht |
|---|---|---|---|
| 1.0 | 1 | `dc927e0db0cf3041a39d9721a67152be4adde50a35cc3eba7779253b4dae597c` | 12/2026 |
