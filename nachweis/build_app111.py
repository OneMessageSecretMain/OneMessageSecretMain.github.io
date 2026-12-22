#!/usr/bin/env python3
"""Version 1.1.1 auf Basis der fertigen 1.1-Ausgabe (build_app.py + build_app11.py mit OMS_VERSION=1.1.1).
(1) Impressum in der App (OWNER), (2) klarer Hinweis, wenn WebAssembly fehlt (iPhone-Blockierungsmodus).
Aufruf: build_app111.py <index.html aus build_app11> <ausgabe/index.html>"""
import base64, hashlib, json, re, sys
src, out = sys.argv[1:3]
s = open(src, encoding="utf-8").read()
def once(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:80]); s = s.replace(old, new)

# 1. Impressum
once('const OWNER={name:"",street:"",city:"",mail:""};',
     'const OWNER={name:"OneMessageSecret",street:"Privates, nicht-kommerzielles Testprojekt",city:"",mail:"OneMessageSecret@proton.me"};')
once('const o=OWNER,lines=[o.name,o.street,o.city,', 'const o=OWNER,lines=[o.name,o.street&&_T(o.street),o.city,')

# 2. Hinweis ohne WebAssembly
T = {
 "Die App kann hier nicht starten": "The app cannot start here",
 "One Message Secret braucht für die Verschlüsselung WebAssembly. Das ist auf diesem Gerät abgeschaltet, meistens durch den Blockierungsmodus des iPhones.":
   "One Message Secret needs WebAssembly for its encryption. It is turned off on this device, usually by the iPhone's Lockdown Mode.",
 "Deine Chats und Schlüssel sind nicht in Gefahr. Sie bleiben verschlüsselt auf diesem Gerät.":
   "Your chats and keys are not at risk. They stay encrypted on this device.",
 "Eine Ausnahme für diese Website hilft meist nicht, weil Apps vom Home-Bildschirm sie nicht beachten. Die App läuft nur, wenn der Blockierungsmodus aus ist. Eine echte iPhone-App ist geplant.":
   "An exception for this website usually does not help, because Home Screen apps ignore it. The app only runs with Lockdown Mode off. A real iPhone app is planned.",
 "Einstellungen → Datenschutz & Sicherheit → Blockierungsmodus": "Settings → Privacy & Security → Lockdown Mode",
 "Nochmal prüfen": "Check again",
 "Privates, nicht-kommerzielles Testprojekt": "Private, non-commercial test project",
}
k = list(T)
html = ('<div id="nowasm" hidden role="alertdialog" aria-labelledby="nowasmt"><div class="gonebox"><i class="ai amber"><svg class="ic" aria-hidden="true"><use href="#i-info"/></svg></i>'
        f'<h2 id="nowasmt">{k[0]}</h2><p>{k[1]}</p><p>{k[2]}</p><p><b>{k[3]}</b></p>'
        f'<button type="button" class="main" id="nowasmgo">{k[5]}</button><small>{k[4]}</small></div></div>\n')
once('<div id="gone" hidden role="alertdialog"', html + '<div id="gone" hidden role="alertdialog"')
once('#gone[hidden]{display:none}', '#gone[hidden]{display:none}\n#nowasm{position:fixed;inset:0;z-index:210;background:var(--bg);display:grid;place-items:center;padding:24px;overflow:auto}#nowasm[hidden]{display:none}#nowasm .gonebox p b{color:var(--text)}')
once('// Startbild ausblenden, sobald die App steht\n', '''// Ohne WebAssembly (z. B. iPhone-Blockierungsmodus) geht keine Verschlüsselung: klar sagen statt englischer Fehlermeldung (Version 1.1.1)
function wasmOk(){try{if(typeof WebAssembly!=="object"||typeof WebAssembly.Module!=="function")return false;const m=new WebAssembly.Module(Uint8Array.of(0,97,115,109,1,0,0,0));return new WebAssembly.Instance(m) instanceof WebAssembly.Instance}catch{return false}}
if(!wasmOk()){$("nowasm").hidden=false;$("nowasm").querySelectorAll("h2,p,b,small,button").forEach(e=>{if(e.children.length===0)e.textContent=_T(e.textContent)})}
$("nowasmgo").onclick=()=>location.reload();
// Startbild ausblenden, sobald die App steht
''')
# 3. „Was der Server sieht“ auf Stand 1.1: Server B sieht keine IP mehr; wer sonst etwas sieht, steht ehrlich dabei
EYE='<svg class="ic" aria-hidden="true"><use href="#i-eye"/></svg>'; OFF='<svg class="ic" aria-hidden="true"><use href="#i-eyeoff"/></svg>'
def li(icon, amber, b, t): return f'<div class="li"><i class="ai {"amber" if amber else ""}">{icon}</i><span><b>{b}</b>{t}</span></div>'
M = {
 "Deine IP-Adresse": "Your IP address",
 "Alles läuft über einen Vermittler. Die App prüft bei jedem Start, dass der Server deine IP nicht sieht.": "Everything goes through a relay. The app checks on every start that the server cannot see your IP.",
 "Wer sonst etwas sieht": "Who else sees something",
 "Der Vermittler (Cloudflare)": "The relay (Cloudflare)",
 "Sieht deine IP-Adresse, aber nur verschlüsselte Daten, und speichert nichts. Ihn betreibt derzeit derselbe Betreiber wie den Server: Das schützt gegen Angreifer und Datenlecks, nicht gegen den Betreiber selbst.": "Sees your IP address but only encrypted data, and stores nothing. It is currently run by the same operator as the server: that protects against attackers and data leaks, not against the operator itself.",
 "GitHub": "GitHub",
 "Liefert die App aus und sieht dabei deine IP-Adresse, aber keine ID und keine Chats.": "Delivers the app and sees your IP address while doing so, but no ID and no chats.",
 "Apple oder Google": "Apple or Google",
 "Nur wenn Benachrichtigungen an sind: Sie sehen, dass und wann dein Handy eine bekommt, ohne Inhalt und ohne Absender.": "Only if notifications are on: they see that and when your phone gets one, without content and without sender.",
 "Ein VPN": "A VPN",
 "Versteckt deine IP-Adresse auch vor dem Vermittler und GitHub.": "Also hides your IP address from the relay and GitHub.",
}
k = list(M)
old_ip = li(EYE, True, "Deine IP-Adresse", "Darüber ließe sich raten, wer wem schreibt. Sendeverzögerung erschwert das, ein VPN versteckt die IP.")
once(old_ip, "")
last_off = li(OFF, False, "Wer schreibt", "In den Umschlägen steht kein Absender, keine genaue Uhrzeit, kein „gelesen“")
once(last_off + '</div>', last_off + li(OFF, False, k[0], k[1]) + '</div>')
last_eye = li(EYE, True, "Grob die Größe", "Vier feste Umschlag-Größen. Mit Tarn-Nachrichten sieht er nicht mehr, welche Post echt ist.")
once(last_eye + '</div>\n</div>', last_eye + '</div>\n<h2>' + k[2] + '</h2>\n<div class="group lst">' + li(EYE, True, k[3], k[4]) + li(EYE, True, k[5], k[6]) + li(EYE, True, k[7], k[8]) + li(OFF, False, k[9], k[10]) + '</div>\n</div>')
for a, b in M.items():
    if a in ("Deine IP-Adresse",): continue
    T[a] = b

m = re.search(r'"Falsche PIN\.":"[^"]*",', s); assert m
s = s[:m.end()] + "".join(json.dumps(a, ensure_ascii=False) + ":" + json.dumps(b, ensure_ascii=False) + "," for a, b in T.items() if json.dumps(a, ensure_ascii=False) + ":" not in s) + s[m.end():]

blocks = re.findall(r"<script>(.*?)</script>", s, re.S); assert len(blocks) == 6
hashes = " ".join("'sha256-" + base64.b64encode(hashlib.sha256(b.encode()).digest()).decode() + "'" for b in blocks)
s, n = re.subn(r"script-src (?:'sha256-[A-Za-z0-9+/=]+' ?)+'wasm-unsafe-eval';", f"script-src {hashes} 'wasm-unsafe-eval';", s); assert n == 1
open(out, "w", encoding="utf-8").write(s)
print("index.html", hashlib.sha256(s.encode()).hexdigest())
