#!/usr/bin/env bash
# Nachbau der App: zeigt, dass die veröffentlichte index.html genau aus diesem Quellcode entsteht.
# Braucht nur bash und python3 (keine Pakete). Aufruf im Ordner nachweis/:  bash nachbauen.sh
# Ergebnis: "GLEICH" heißt, die index.html im Hauptordner ist Byte für Byte der Nachbau.
set -euo pipefail
cd "$(dirname "$0")"
# ---- Bauwerte (alle öffentlich) ----
# Version 1.4 baut auf 1.3 auf. Den Schritt auf 1.4 (Build 8) macht build_app14.py, den auf 1.4.1 (Build 9) build_app141.py, den auf 1.5 (Build 10) build_app15.py, den auf 1.5.1 (Build 11) build_app151.py, den auf 1.6 (Build 12) build_app16.py, den auf 1.7 (Build 13) build_app17.py. Version 1.8 (Build 14) wurde nie einzeln veröffentlicht: build_app18.py ist ein Zwischenschritt, den auf 1.9 (Build 15) macht build_app19.py.
VERSION=1.3
BUILD=7
SUPPORT="Q4WUC23W"
SUPPORT_FP='{"Q4WUC23W":"yre5Yy4JD4OkM_G-"}'
SUPABASE="https://tcvqeylxzttjqephqgho.supabase.co"
PUBKEY="sb_publishable_Iwxh_d3XHM15qehFKvFm0Q_D1qQdNoS"
KONTO="OneMessageSecretMain"
VERMITTLER="https://oms-a.onemessagesecret.workers.dev"
# --------------------------------------------------------
echo "Basis (One Message 1.25):  $(sha256sum basis-1.25.txt | cut -c1-64)"
echo "  erwartet:                aaa37b099ae9a271798a30660fdeda7e10d6ec7ac3d7af0580c13adb68fcbdd8"
# Die zwei App-Symbole liegen als Text in symbole.json, weil manche Handys PNG-Dateien beim Hochladen verändern.
python3 -I -c 'import base64,json
for n,d in json.load(open("symbole.json")).items(): open(n,"wb").write(base64.b64decode(d))'
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
mkdir -p "$T/a"
OMS_SUPPORT="$SUPPORT" OMS_SUPPORT_FP="$SUPPORT_FP" OMS_VERSION="$VERSION" OMS_BUILD="$BUILD" \
  python3 -I build_app.py basis-1.25.txt ../sw.js "$T/a" "$SUPABASE" "$PUBKEY" "$KONTO" >/dev/null
python3 -I build_app11.py "$T/a/index.html" hpke.js "$T/b.html" "$VERMITTLER" gateway_oeffentlich.json >/dev/null
python3 -I build_app111.py "$T/b.html" "$T/c.html" >/dev/null
python3 -I build_app12.py "$T/c.html" "$T/d.html" >/dev/null
python3 -I build_app13.py "$T/d.html" "$T/e.html" >/dev/null
python3 -I build_app14.py "$T/e.html" "$T/f.html" >/dev/null
python3 -I build_app141.py "$T/f.html" "$T/g.html" >/dev/null
python3 -I build_app15.py "$T/g.html" "$T/h.html" >/dev/null
python3 -I build_app151.py "$T/h.html" "$T/i.html" >/dev/null
python3 -I build_app16.py "$T/i.html" "$T/j.html" >/dev/null
python3 -I build_app17.py "$T/j.html" "$T/k.html" >/dev/null
python3 -I build_app18.py "$T/k.html" "$T/l.html" >/dev/null
python3 -I build_app19.py "$T/l.html" "$T/index.html" >/dev/null
echo "Zwischenstand 1.3:        $(sha256sum "$T/e.html" | cut -c1-64)"
echo "  erwartet:                864ec42d594ef148605af12e18c3d57e3533f1cd5bdd09e14bdbd795ff2470d5"
A=$(sha256sum "$T/index.html" | cut -c1-64); B=$(sha256sum ../index.html | cut -c1-64)
echo "Nachbau index.html:        $A"
echo "Veröffentlichte index.html: $B"
if [ "$A" = "$B" ]; then echo "GLEICH: Die App entsteht genau aus diesem Quellcode."; else echo "ANDERS: Nachbau und veröffentlichte Datei unterscheiden sich!"; exit 1; fi
echo "sw.js:                     $(sha256sum ../sw.js | cut -c1-64)"
echo "  (muss in pruefsummen.md und in SW_OK der App stehen)"
