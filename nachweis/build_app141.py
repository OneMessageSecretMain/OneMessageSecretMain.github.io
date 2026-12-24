#!/usr/bin/env python3
"""Version 1.4.1 auf Basis der 1.4-Ausgabe: nur eine Sicherheits-Reparatur, sonst nichts.
Behoben: Ein bestätigter Kontakt mit veränderter App konnte mit einer kaputten Gruppen-Einladung die Chatliste
abstürzen lassen, nach dem nächsten Sperren ließ sich die App nicht mehr öffnen (Prüfungen N33).
Aufruf: build_app141.py <index.html aus build_app14> <ausgabe/index.html>"""
import base64, hashlib, re, sys
src, out = sys.argv[1:3]
s = open(src, encoding="utf-8").read()
def on(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:70]); s = s.replace(a, b)

# 1. Eingang: nur echte Texte sind IDs (eine Liste wie ["ABCDEFGH"] rutschte durch die Prüfung)
on('&&g.m.every(x=>/^[A-Z0-9]{8}$/.test(x));', '&&g.m.every(isId);')
on('function learnGroup(g,sender){', 'const isId=x=>typeof x==="string"&&/^[A-Z0-9]{8}$/.test(x),isTx=(...l)=>l.every(x=>typeof x==="string");\nfunction learnGroup(g,sender){')
on('[...new Set(g.a)].filter(x=>members', '[...new Set(g.a)].filter(x=>isId(x)&&members')
on('w:/^[A-Z0-9]{8}$/.test(x.w)?x.w:""', 'w:isId(x.w)?x.w:""')
on('x.e===VOTE&&MIDRE.test(x.id)&&/^[A-Z0-9]{8}$/.test(x.w)', 'x.e===VOTE&&isTx(x.id)&&MIDRE.test(x.id)&&isId(x.w)')
on('x.e===PART&&MIDRE.test(x.id)', 'x.e===PART&&isTx(x.id)&&MIDRE.test(x.id)')
on('if(/^[A-Za-z0-9_-]{22}$/.test(x.t)&&/^[A-Za-z0-9_-]{43}$/.test(x.p))vok', 'if(isTx(x.t,x.p)&&/^[A-Za-z0-9_-]{22}$/.test(x.t)&&/^[A-Za-z0-9_-]{43}$/.test(x.p))vok')
on('if(/^[A-Za-z0-9+\\/]{16}$/.test(x.g)&&/^[A-Za-z0-9_-]{22}$/.test(x.t))jrq', 'if(isTx(x.g,x.t)&&/^[A-Za-z0-9+\\/]{16}$/.test(x.g)&&/^[A-Za-z0-9_-]{22}$/.test(x.t))jrq')
# 2. Zeitstempel des Quanten-Schlüssels: höchstens ein Tag in der Zukunft
on('un64(x.q.k).length===1184&&', 'un64(x.q.k).length===1184&&x.q.a<Date.now()+864e5&&')
# 3. Schon kaputte Gruppen beim Öffnen reparieren, damit Betroffene wieder hineinkommen
on('  me.fails=0;me.blockedUntil=0;me.calcFails=0;save();', '''  for(const [k,g] of Object.entries(me.groups||{}))if(!g||typeof g.name!=="string"||!Array.isArray(g.members)||!g.members.every(isId)){
    const m=(g&&Array.isArray(g.members)?g.members:[]).filter(isId),all={...me.groups};if(m.includes(me.id))all[k]={...g,name:typeof g.name==="string"?g.name:_T("Gruppe"),members:m};else delete all[k];me.groups=all}
  me.fails=0;me.blockedUntil=0;me.calcFails=0;save();''')
# 4. Zweites Netz: Ein einzelner kaputter Chat nimmt nie mehr die ganze Liste mit
on('.map(chatRow));', '.map(k=>{try{return chatRow(k)}catch(e){console.warn(e);return ""}}));')

# 5. Versionsnummer
s, n = re.subn(r'([Vv]ersion) 1\.4(?![.0-9)])', r'\1 1.4.1', s); assert n == 10, n
on('id="version" data-build="8"', 'id="version" data-build="9"')
blocks = re.findall(r"<script>(.*?)</script>", s, re.S); assert len(blocks) == 6
h = " ".join("'sha256-" + base64.b64encode(hashlib.sha256(b.encode()).digest()).decode() + "'" for b in blocks)
s, n = re.subn(r"script-src (?:'sha256-[A-Za-z0-9+/=]+' ?)+'wasm-unsafe-eval';", f"script-src {h} 'wasm-unsafe-eval';", s); assert n == 1
open(out, "w", encoding="utf-8").write(s)
print("index.html", hashlib.sha256(s.encode()).hexdigest(), len(s))
