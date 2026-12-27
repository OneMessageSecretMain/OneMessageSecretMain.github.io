# One Message Secret: Prüfsummen der veröffentlichten Versionen

Jede Version der App ist eine einzige Datei, `index.html`. Ihre SHA-256-Prüfsumme steht hier
und in der App unter **Einstellungen > Sicherheitsstatus > Fingerabdruck dieser App-Version**.
Stimmen beide überein, hast du genau die veröffentlichte Datei. Die Unterschrift dazu steht in `index.sig`
und lässt sich mit `signatur_pruefen.py` prüfen.

| Version | Build | SHA-256 von index.html | Veröffentlicht |
|---|---|---|---|
| 1.7 | 13 | `16d1c18f0b42e593f7f9c646c4b04f1810503d41bd7cd497d694700fc65013b9` | 12/2026 |
| 1.6 | 12 | `bdc598196d7f9d3886b2f0f0a872287f154b60ff9650a0740a3dca654d63cd75` | 12/2026 |
| 1.5 | 10 | `2c606b60c8868984d1912ff821efeb42bf243c82ed8f0b3681c9e23f8c9d5c7b` | 12/2026 |
| 1.4.1 | 9 | `df1fbcbeeee61c92f8c733aa6ce774c462bbc7b9a7ad2e498581ac815950913c` | 12/2026 |
| 1.4 | 8 | `bee85577ed5d7f08a38f900d52147cf5167a7a07ef99a34d29e78ffa0ef9094a` | 12/2026 |
| 1.2 | 6 | `17175cdd22687af88a9fef372827cc3507fa4633bb32ead1c45eb1a7f964ecc3` | 12/2026 |
| 1.1.2 | 5 | `a4d7cc78436dea99f3a9bfd290e8e7a873db8bea7ff597dfde246fefac3bde99` | 12/2026 |
| 1.1.1 | 4 | `412ce036d8dd609b1388f744e295ca82e03991bcf994f77759b6a162a2c37858` | 12/2026 |
| 1.1 | 3 | `88c3b3184ba977ffd125205d0108c1320579f22ec97fd7a678f25f2bfdb1f594` | 12/2026 |
| 1.0.1 | 2 | `52f4f6021c6a4698b4e1d80793a96b6ae6f4fd426f26ea66e8f18c5ef06e5bcf` | 12/2026 |
| 1.0 | 1 | `5b0a8f590dcc6afd25e7e384a07e4f3998d88452ba60f24c0efe0eaf1db00c66` | 12/2026 |
