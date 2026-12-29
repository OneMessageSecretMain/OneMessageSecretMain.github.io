#!/usr/bin/env python3
"""Version 1.8 auf Basis der 1.7-Ausgabe: geführte Einrichtung „Höchster Schutz“, neuer Verifizierungs-Code, Einmal-Videos, alle Emojis als
Reaktion, Fotos zuschneiden und drehen, Aufnahme mit Pause, Seiten „Privatsphäre“ und „Eingebauter Schutz“, Erklärungen, mehr Farben,
neues Symbol, gesperrte IDs, ab 18. Server 1.4, sw.js unverändert.
Aufruf: build_app18.py <index.html aus build_app17> <ausgabe/index.html>"""
import base64, hashlib, json, os, re, sys
src, out = sys.argv[1:3]
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); sys.dont_write_bytecode = True
import texte18
s = open(src, encoding="utf-8").read()
lies = lambda n: open(os.path.join(D, n), encoding="utf-8").read()
def once(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:120]); s = s.replace(old, new)
I = lambda n: f'<svg class="ic" aria-hidden="true"><use href="#i-{n}"/></svg>'
J = lambda x: json.dumps(x, ensure_ascii=False)

# 1. Neue Zeichen
SYM = {
 "schildh": "M12 3l7 3v5c0 4.6-3 8-7 10-4-2-7-5.4-7-10V6zM9 12l2.2 2.2L15.2 10", "uhr": "M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM12 7v5l3.5 2",
 "misch": "M3.500 7H7l9 10h4M3.500 17H7l2.600-2.900M13.300 9.900L16 7h4M18 4.800L20.200 7 18 9.200M18 14.800l2.200 2.200-2.200 2.200",
 "chatlock": "M20 10V7a3 3 0 0 0-3-3H6a3 3 0 0 0-3 3v7a3 3 0 0 0 3 3v3l3.400-3H10M13.500 15.500h7V21h-7zM15 15.500V14a2 2 0 0 1 4 0v1.500",
 "pw": "M5.500 8h13A2.500 2.500 0 0 1 21 10.500v3a2.500 2.500 0 0 1-2.500 2.500h-13A2.500 2.500 0 0 1 3 13.500v-3A2.500 2.500 0 0 1 5.500 8zM8 12h.01M12 12h.01M16 12h.01",
 "sos": "M6 17v-4.500a6 6 0 0 1 12 0V17M4 17h16v3.500H4zM12 2.500v1.300M4 5.500l1 1M20 5.500l-1 1M9.500 12.500a2.500 2.500 0 0 1 2.500-2.500",
 "server": "M5.500 4h13A1.500 1.500 0 0 1 20 5.500v4a1.500 1.500 0 0 1-1.500 1.500h-13A1.500 1.500 0 0 1 4 9.500v-4A1.500 1.500 0 0 1 5.500 4zM5.500 13h13a1.500 1.500 0 0 1 1.500 1.500v4a1.500 1.500 0 0 1-1.500 1.500h-13A1.500 1.500 0 0 1 4 18.500v-4A1.500 1.500 0 0 1 5.500 13zM8 7.500h.01M8 16.500h.01",
 "regler": "M4 7h8.500M17.500 7H20M4 17h2.500M11.500 17H20M15 4.500a2.500 2.500 0 1 0 0 5 2.500 2.500 0 0 0 0-5zM9 14.500a2.500 2.500 0 1 0 0 5 2.500 2.500 0 0 0 0-5z",
 "lagen": "M12 4l8.500 4L12 12 3.500 8zM3.500 12l8.500 4 8.500-4M3.500 16l8.500 4 8.500-4", "vorschau": "M6 5h12a3 3 0 0 1 3 3v8a3 3 0 0 1-3 3H6a3 3 0 0 1-3-3V8a3 3 0 0 1 3-3zM7.500 10h9M7.500 14h5",
 "alarm": "M8.300 3h7.400L21 8.300v7.400L15.700 21H8.300L3 15.700V8.300zM12 8v4.500M12 16h.01",
 "flamme": "M12 3c.600 3.600 5.500 5.700 5.500 11a5.500 5.500 0 0 1-11 0c0-2.200 1-3.700 2.200-5 .200 1.500.800 2.300 1.700 2.800C10.200 8.800 10.400 5.800 12 3z",
 "schrift": "M3 18L7.300 6h.900l4.300 12M4.500 14h6.500M21 11v7M21 14.500a2.900 3.500 0 1 1-5.800 0 2.900 3.500 0 0 1 5.800 0z", "tropfen": "M12 3.500c3.300 4 6 7 6 10.500a6 6 0 0 1-12 0c0-3.500 2.700-6.500 6-10.500z",
 "reihen": "M4 6h16M4 10h16M4 14h16M4 18h16", "wind": "M3.500 9.500H14A2.500 2.500 0 1 0 11.500 7M3.500 13.500H18a2.500 2.500 0 1 1-2.500 2.500M3.500 17.500h7",
 "kalender": "M6 5.500h12a2 2 0 0 1 2 2V18a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V7.500a2 2 0 0 1 2-2zM4 10h16M8.500 3.500v4M15.500 3.500v4M10 13l4 4M14 13l-4 4",
 "enter": "M20 5v6a3 3 0 0 1-3 3H4.500M8.500 10l-4 4 4 4", "laut": "M4 9.500v5h3.500L12 18.500v-13L7.500 9.500zM15.500 9a4.200 4.200 0 0 1 0 6M18.300 6.300a8 8 0 0 1 0 11.400",
 "note": "M9 18V6.500L19 4v11.500M6.500 15.500a2.500 2.500 0 1 0 0 5 2.500 2.500 0 0 0 0-5zM16.500 13a2.500 2.500 0 1 0 0 5 2.500 2.500 0 0 0 0-5z", "vibr": "M9.500 4h5A1.500 1.500 0 0 1 16 5.500v13a1.500 1.500 0 0 1-1.500 1.500h-5A1.500 1.500 0 0 1 8 18.500v-13A1.500 1.500 0 0 1 9.500 4zM4.500 9v6M19.500 9v6",
 "maske": "M5 20.500V11a7 7 0 0 1 14 0v9.500l-2.300-2-2.350 2-2.350-2-2.350 2-2.350-2zM9.500 11h.01M14.500 11h.01", "weguser": "M10 4a4 4 0 1 0 0 8 4 4 0 0 0 0-8zM3 20a7 7 0 0 1 10.500-5.500M16 16l4.500 4.500M20.500 16L16 20.500",
 "ring": "M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8zM5.700 5.700l3.400 3.400M14.900 14.900l3.400 3.400M18.300 5.700l-3.400 3.400M9.100 14.900l-3.400 3.400",
 "drehen": "M20 12a8 8 0 1 1-2.400-5.700L20 8.500M20 4v4.500h-4.500", "schnitt": "M7 2.500V17h14.500M2.500 7H17v14.500", "smile": "M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM8.500 14a4.300 4.300 0 0 0 7 0M9 9.500h.01M15 9.500h.01",
}
once('<symbol id="i-check"', "".join(f'<symbol id="i-{k}" viewBox="0 0 24 24"><path d="{v}"/></symbol>' for k, v in SYM.items()) + '<symbol id="i-check"')

# 2. Seiten: Privatsphäre, Eingebauter Schutz, gesperrte ID
a = s.index('<h2>Privatsphäre</h2><div class="group">\n<label class="row"><span>Unbekannte blockieren'); b = s.index('<h2>Notfall</h2><div class="group">', a); privat = s[a:b]
s = s[:a] + f'<div class="group"><button class="row nav" type="button" data-open="privacy"><i class="ai">{I("eyeoff")}</i><span>Privatsphäre</span>{I("next")}</button></div>\n' + s[b:]
privat = privat.replace('<h2>Privatsphäre</h2>', "", 1)
up = lambda z, t: f'<button class="up" type="button" data-open="{z}">{I("back")}{t}</button>'
seiten = f'<div data-page="privacy" hidden>{up("security", "Sicherheit")}<h1>Privatsphäre</h1>\n{privat}</div>\n<div data-page="schutz" hidden>{up("main", "Einstellungen")}<h1>Eingebauter Schutz</h1><div id="sch18" class="me151"></div></div>\n'
i = s.index('<div data-page="notfall" hidden>'); s = s[:i] + seiten + s[i:]
i = s.index('<button class="row nav c-orange" type="button" id="support">'); s = s[:i] + f'<button class="row nav c-green" type="button" data-open="schutz"><i class="tile t-green">{I("schildh")}</i><span>Eingebauter Schutz</span>{I("next")}</button>\n' + s[i:]
a = s.index('<div class="g14"><details class="auf14"><summary><span class="z14"><i>' + I("lock") + '</i><span>So schützt dich die App'); b = s.index('</details>', a) + 10
s = s[:a] + f'<div class="g14"><button class="z14" type="button" data-open="schutz"><i>{I("schildh")}</i><span>So schützt dich die App<small>In vier Punkten erklärt</small></span><svg class="ic nx" aria-hidden="true"><use href="#i-next"/></svg></button>' + s[b:]
i = s.index('<div id="swalarm" hidden')
s = s[:i] + f'''<div id="sperr18" hidden role="alertdialog" aria-labelledby="sp18t"><div><i class="sp18i">{I("lock")}</i><h2 class="tt14" id="sp18t">Deine ID wurde gesperrt</h2><p>Nach einer geprüften Meldung haben wir diese ID wegen eines Verstoßes gegen die Nutzungsregeln gesperrt. Du kannst keine Nachrichten mehr senden oder empfangen. Deine Chats bleiben auf diesem Gerät.</p><p>Hältst du das für einen Fehler, schreib uns: OneMessageSecret@proton.me</p><button type="button" class="kn14" id="sp18mail">E-Mail-Adresse kopieren</button><button type="button" class="kn14 leise" id="sp18chat">Chats ansehen</button><button type="button" class="kn14 ohne" id="sp18weg">ID löschen</button></div></div>
''' + s[i:]
a = s.index('<h2 id="swatitle">'); b = s.index('</div></div>', a)
s = s[:a] + '<h2 id="swatitle">Die App ist gesperrt</h2><p>Der Teil der App, der Updates prüft, wurde verändert. Jemand könnte versuchen, die App auszutauschen.</p><p><b>Gib dein Passwort nicht ein.</b> Schließe die App und melde dich unter OneMessageSecret@proton.me.</p><p class="swahash">Gefundene Prüfsumme:<br><code id="swahash">–</code></p><button type="button" class="main" id="swaok">Erneut prüfen</button>' + s[b:]
once('swBadHash=h;$("swahash").textContent=h.match(/.{4}/g).join(" ");$("swalarm").hidden=false;', 'swBadHash=h;$("swahash").textContent=h.match(/.{4}/g).join(" ");swSperr18();')
s, n = re.subn(r'\$\("swaok"\)\.onclick=\(\)=>\{\$\("swalarm"\)\.hidden=true;updBar\([^\n]*\n', '', s); assert n == 1
once('    if(/Anmeldung/i.test(info.message||"")&&!again&&args', '    if(/ID gesperrt/.test(info.message||"")&&args&&"p_token" in args){gesA18=true;if(Date.now()-gesT18>36e5)gesperrt18();throw Object.assign(new Error(_T("Deine ID wurde gesperrt. Du kannst nichts senden.")),{still:1})}\n    if(/Anmeldung/i.test(info.message||"")&&!again&&args')

once('if(name==="privacy")name="security";if(name==="security")fillBlocked();', 'if(name==="privacy")fillBlocked();')

once('if(!/^\\u0000(vok|vck|tck|jrq|rcpt|del):/.test(plain.replace(', 'if(!istVc18(plain)&&!/^\\u0000(vok|vck|tck|jrq|rcpt|del):/.test(plain.replace(')

once('  return r.text?JSON.parse(r.text):null;', '  if(gesA18&&args&&"p_token" in args&&name!=="delete_account")gesA18=false;\n  return r.text?JSON.parse(r.text):null;')
once('async function api(name,args,again,opt){', 'let gesA18=false;\nasync function api(name,args,again,opt){')

# 3. Reaktionen, Fotos, Aufnahme, Einmal-Videos
once('<button type="button" data-react="🙏">🙏</button></div>', f'<button type="button" data-react="🙏">🙏</button><button type="button" id="mehr18" aria-label="Weitere Emojis">{I("plus")}</button></div>')
once('(x.e===""||EMOJI.includes(x.e)))react=', '(x.e===""||EMOJI.includes(x.e)||emoOk18(x.e)))react=')
once('<div id="pps" hidden></div><label class="one">', f'<div id="ppfmt"><button type="button" data-f="0" aria-pressed="true">Frei</button><button type="button" data-f="1">1:1</button><button type="button" data-f="1.3333">4:3</button><button type="button" data-f="1.7778">16:9</button></div><div id="ppcutbar"><button type="button" id="ppcutx">Abbrechen</button><button type="button" id="ppcutok">Übernehmen</button></div><div id="pptools"><button type="button" id="ppcut">{I("schnitt")}<span>Zuschneiden</span></button><button type="button" id="pprot">{I("drehen")}<span>Drehen</span></button></div><div id="pps" hidden></div><label class="one">')
once('<div id="recw" aria-hidden="true"></div>', f'<button id="rech" type="button" aria-label="Anhören" hidden>{I("play")}</button><div id="recw" aria-hidden="true"></div>')
once('<button id="recgo" type="button"', f'<button id="recp" type="button" aria-label="Pause">{I("pause")}</button><button id="recgo" type="button"')
once('a.onended=()=>{a.currentTime=0;draw();box.classList.remove("lauf14")};', 'a.onended=()=>{a.currentTime=0;draw();box.classList.remove("lauf14");naechste18(box)};')
once('<div class="go" id="vpgow">', f'<label class="one">{I("eye")}<span>Einmal</span><input type="checkbox" role="switch" id="vpone" aria-label="Nur einmal ansehen"></label><div class="go" id="vpgow">')
once('$("vpt").value="";$("vpcut").hidden=true;', '$("vpt").value="";$("vpone").checked=false;$("vpone").onchange();$("vpcut").hidden=true;')
once('text=$("vpt").value.trim();\n', 'ein=$("vpone").checked,text=ein?"":$("vpt").value.trim();\n')
once('()=>post(c,VTXT,{vid:{meta:VIDEO+JSON.stringify(m),data}})', '()=>ein?post(c,OVTXT,{vid:{meta:VIDEO+JSON.stringify(m),data},once:true,ttl:30}):post(c,VTXT,{vid:{meta:VIDEO+JSON.stringify(m),data}})')
once('const TEXTMAX=8000,VIDEO=', 'const OVTXT="👁 Einmal-Video. Öffne die neueste Version von One Message Secret, um es zu sehen.",TEXTMAX=8000,VIDEO=')
once('if(opt.vid){rec.text=opt.vid.meta;', 'if(opt.vid){if(opt.once)rec.ov=1;rec.text=opt.vid.meta;')
once('if(once){rec.text=ONCE+JSON.stringify({s:1});', 'if(once){rec.text=ONCE+JSON.stringify({s:1,...(rec.ov?{v:1}:{})});if(rec.ov){delete rec.ov;await bigDel([["v",rec.mid]])}')
once('const once=isOnce(rec),left=', 'const once=isOnce(rec)||!!rec.ov,left=')
once('(isVid(rec)?VTXT:isDat(rec)?FTXT:rec.text);', '(isVid(rec)?rec.ov?OVTXT:VTXT:isDat(rec)?FTXT:rec.text);')
once('  if(r.text===FTXT&&mineOk(f))', '  if(r.text===OVTXT&&mineOk(f)){const v=await vidJoin(f,r.u).catch(()=>null);r.text=v?ONCE+JSON.stringify({v:JSON.parse(v.slice(VIDEO.length))}):_T("🎬 Video (nicht vollständig angekommen)")}\n  if(r.text===FTXT&&mineOk(f))')
once('    }else if(isVid(rec)){el.append(...vidEl(rec));', '    }else if(rec.ov){el.append(onceEl(c,rec));el.classList.add("oncemsg");\n    }else if(isVid(rec)){el.append(...vidEl(rec));')
once('if(r.text.startsWith("\\u0000once:"))return _T("👁 Einmal-Foto");', 'if(r.text.startsWith("\\u0000once:"))return "👁 "+onceName18(r);', 2)
once('if(isVid(r))return _T("🎬 Video");', 'if(r.ov)return "👁 "+_T("Einmal-Video");if(isVid(r))return _T("🎬 Video");', 2)
once('once14(b,n?(ps.length>1?_T("Einmal-Foto · geöffnet von ")+n+_T(" von ")+ps.length:_T("Einmal-Foto · geöffnet")):_T("Einmal-Foto · noch nicht geöffnet"));', 'once14(b,onceName18(el.rec)+" · "+(n?ps.length>1?_T("geöffnet von ")+n+_T(" von ")+ps.length:_T("geöffnet"):_T("noch nicht geöffnet")));')
once('if(picOk(r))l.push({a:"foto",r});else if(isVid(r))', 'if(picOk(r))l.push({a:"foto",r});else if(isVid(r)&&!r.ov)')

# 4. Verifizieren: neuer Code, volle Prüfsummen in QR-Code, Link und Sicherheitsnummer
once('  return {fp,out:await vcode(mine,theirs),inn:await vcode(theirs,mine)};', '''  const voll=async(a,b)=>b64u(await crypto.subtle.digest("SHA-256",enc.encode("onemessage-schluessel|"+a+"|"+b)));
  return {fp,out:await vcode(mine,theirs),inn:await vcode(theirs,mine),ho:await voll(mine,theirs),hi:await voll(theirs,mine),paar:[mine,theirs].sort()};''')
once('t:c.id,c:k.out}))));', 't:c.id,c:k.out,h:k.ho}))));')
once('  if(p.c!==k.inn){', '  if(p.h!==undefined?p.h!==k.hi:p.c!==k.inn){')
once('function showVerifyQr(){', 'function showVerifyQr(alt){'); once('["OM1",t,key,me.id,c.id,k.out.replace(/-/g,"")].join(".")', '(alt===true?["OM1",t,key,me.id,c.id,k.out.replace(/-/g,"")]:["OM2",t,key,me.id,c.id,k.ho]).join(".")')
once('    if((m=/^OMSN1:(\\d{60})$/.exec(txt)))return await snCompare(m[1]);', '''    if((m=/^OMSN2:(\\d{60})$/.exec(txt)))return await snCompare(m[1]);
    if(/^OMSN1:/.test(txt))throw new Error(_T("Dein Kontakt nutzt eine ältere Version. Für die Sicherheitsnummer braucht ihr beide Version 1.8."));
    if((m=/^OM2\\.([A-Za-z0-9_-]{22})\\.([A-Za-z0-9_-]{43})\\.([A-Z0-9]{8})\\.([A-Z0-9]{8})\\.([A-Za-z0-9_-]{43})$/.exec(txt)))return await qrVerify(m[1],m[2],m[3],m[4],m[5],true);''')
once('async function qrVerify(t,key,from,to,code){', 'async function qrVerify(t,key,from,to,code,neu){'); once('  if(code!==k.inn.replace(/-/g,"")){await chat(from);', '  if(code!==(neu?k.hi:k.inn.replace(/-/g,""))){await chat(from);')
a = s.index('async function safetyNumber(fp){'); b = s.index('\n}\n', a) + 3
s = s[:a] + '''async function safetyNumber(paar){
  const out=[];for(const x of paar){const h=new Uint8Array(await crypto.subtle.digest("SHA-512",enc.encode("onemessage-safety2|"+x)));
    for(let i=0;i<6;i++){let v=0;for(let j=0;j<5;j++)v=v*256+h[i*5+j];out.push(String(v%100000).padStart(5,"0"))}}
  return out;
}
''' + s[b:]
once('sn=await safetyNumber(k.fp)', 'sn=await safetyNumber(k.paar)'); once('(await safetyNumber(c.keys[c.id].fp))', '(await safetyNumber(c.keys[c.id].paar))'); once('qrSvg("OMSN1:"+snOpen.sn)', 'qrSvg("OMSN2:"+snOpen.sn)')
once('/^[qacxhjigb]$/.test(x.k))nk=x;', '''/^[qacxhjigb]$/.test(x.k))nk=x;
      else if(x.e==="vc"&&MIDRE.test(x.id)&&/^[12xa]$/.test(x.k)&&isTx(x.n)&&/^[A-Za-z0-9_-]{22}$/.test(x.n)&&(x.k==="x"||x.k==="a"||isTx(x.p)&&/^[A-Za-z0-9_-]{43}$/.test(x.p)))nk=x;''')
once('  if(r.nk)return ["x","c","i","j"].includes(r.nk.k)?', '  if(r.nk)return r.nk.e!=="vc"&&["x","c","i","j"].includes(r.nk.k)?')
a = s.index('<ol class="vsteps" id="vsteps">'); b = s.index('</ol>', a) + 5; alt = s[a:b]
i = alt.index('<li><i>2</i>'); j = alt.index('<li><i>3</i>'); alt = alt[:i] + '<li hidden>' + alt[i + 4:j] + alt[j:].replace('<li><i>3</i>', '<li><i>2</i>', 1)
i = alt.index('<button id="sharecode"'); alt = alt.replace('<button id="sharecode"', '<button hidden id="sharecode"', 1)
k = alt.index('<small class="sharehint">'); alt = alt[:k] + alt[alt.index('</small>', k) + 8:]
s = s[:a] + f'<div id="vc18" hidden></div><details id="alt18" hidden><summary>Dein Kontakt nutzt eine ältere Version?</summary>{alt}<button type="button" class="pillbtn soft" id="qralt18">{I("qr")}QR-Code für ältere Version</button></details>' + s[b:]
once('"kal","weg","kzeit","wieder","fort"', '"kal","vc18","vcw18","weg","kzeit","wieder","fort"')
once('"kal","pending","owe","kzeit","wieder"]);', '"kal","pending","owe","kzeit","wieder","vc18","vcw18"]);')

# 5. Höchster Schutz, Start, Farben, Suche
once('decoy:true,jitter:true};\nconst hsVoll', 'decoy:true,jitter:true,disguise:true,noSuggest:true,newDevWarn:true};\nconst hsVoll')
once('Z("shield",_T("Weniger Spuren am Server"),_T("Tarn-Nachrichten und zufällige Verzögerung"))', 'Z("maske",_T("Weniger Spuren am Server"),_T("Tarn-Nachrichten und zufällige Verzögerung")),Z("mic",_T("Stimme verstellt"),_T("In deinen Sprachnachrichten")),Z("text",_T("Ohne Wortvorschläge"),_T("Keine Autokorrektur beim Schreiben")),Z("phone",_T("Warnung bei neuem Gerät"),_T("Wenn deine ID woanders angemeldet wird"))')
once('preview:true,disguise:true,blockUnknown:false', 'preview:true,disguise:false,blockUnknown:false')
once('me={id,pub,contacts:{},v20:true,', 'me={id,pub,contacts:{},v20:true,m18:1,')
once('$("wgo").onclick=()=>{w();rundgang16(0)};', '$("wgo").onclick=()=>{w();start18()};')
once('<option value="orange">Orange</option></select>', '<option value="orange">Orange</option><option value="pink">Rosa</option><option value="teal">Türkis</option><option value="white">Weiß</option></select>')
once('orange:"#ff9f0a"};', 'orange:"#ff9f0a",pink:"#ff6fae",teal:"#40cbe0",white:"#f2f2f7"};')
once('accent:"grün blau lila orange"', 'accent:"grün blau lila orange rosa pink türkis weiß"')
once('["account","report","stars","discover"].includes(id)', '["account","report","stars","discover","schutz"].includes(id)')

# 6. Wortwahl
EN = "const EN=new Map("; e0 = s.index(EN); e1 = s.index("\n", e0)
woerter = {json.loads(x): json.loads(y) for x, y in re.findall(r'("(?:[^"\\]|\\.)*"):("(?:[^"\\]|\\.)*")(?=[,}])', s[e0:e1])}
fehlt = [t for t in texte18.GANZ if t not in woerter]; assert not fehlt, ("nicht in der App", fehlt)
kopf, mitte, ende = s[:e0], s[e0:e1], s[e1:]; esc = lambda t: J(t)[1:-1]; umb = {k: v[0] for k, v in texte18.GANZ.items()}
muster = re.compile("|".join(re.escape(x) for x in sorted({esc(k) for k in umb} | set(umb), key=len, reverse=True)))
def tausch(teil):
    def f(m):
        i, j = m.span(); v = teil[i - 1:i]; n = teil[j:j + 1]
        if v == " " and teil[:i].rstrip(" ")[-1:] == ">": v = ">"
        if n == " " and teil[j:j + 40].lstrip(" ")[:1] == "<": n = "<"
        if not (v in ('"', ">", "\n") and n in ('"', "<", "\n")): return m.group(0)
        t = m.group(0); r = umb.get(t); r = r if r is not None else umb[json.loads('"' + t + '"')]; return esc(r) if v == '"' else r
    return muster.sub(f, teil)
kopf, ende = tausch(kopf), tausch(ende)
liste = {}
for t in woerter: liste.setdefault(umb.get(t, t), texte18.GANZ[t][1] if t in texte18.GANZ else woerter[t])
liste.update(json.loads(lies("englisch18.json")))
m = re.match(r'const EN=new Map\(LANG==="en"\?Object\.entries\(\{', mitte); assert m
rest = mitte[max(x.end() for x in re.finditer(r'"(?:[^"\\]|\\.)*":"(?:[^"\\]|\\.)*"', mitte)):]
s = kopf + m.group(0) + ",".join(J(a) + ":" + J(b) for a, b in liste.items()) + rest + ende

# 7. Aussehen
B = ":is(#_a#_b#_c#_d#_e#_f#_g#_h#_i#_j#_k#_l#_m,html)"; V = B
regeln = [",".join(V + " " + x.strip() for x in sel.split(",")) + "{" + ";".join(d.strip() + ("" if d.strip().startswith("--") else "!important") for d in body.split(";") if d.strip()) + "}"
          for sel, body in re.findall(r"([^{}]*)\{([^{}]*)\}", lies("app18.css").replace("@@ROH@@", ""))]
i = s.rindex("</style>", 0, s.index("<body")); s = s[:i] + "/* ---------- Version 1.8 ---------- */\n" + "\n".join(regeln) + "\n" + lies("app18roh.css").replace("@F", B) + s[i:]

# 8. Neues Symbol (Schlüssel, dessen Griff eine Sprechblase ist)
for rel, datei in (("apple-touch-icon", "symbol-180.png"), ("icon", "symbol-96.png")):
    d = base64.b64encode(open(os.path.join(D, datei), "rb").read()).decode()
    s, n = re.subn(rf'(<link rel="{rel}" href=")data:image/png;base64,[A-Za-z0-9+/=]+(")', lambda m: m.group(1) + "data:image/png;base64," + d + m.group(2), s); assert n == 1, (rel, n)

once('// ---------- Sicherheitsstatus (Version 49) ----------\n', 'info18();\n// ---------- Sicherheitsstatus (Version 49) ----------\n')

once('<a href="konto-loeschen.html" target="_blank" rel="noopener">Konto löschen</a></p>', '<a href="konto-loeschen.html" target="_blank" rel="noopener">Konto löschen</a> · <a href="kinderschutz.html" target="_blank" rel="noopener">Schutz von Kindern</a></p>')

# 9. Code, Version, Prüfsummen
js = lies("app18.js").replace("@@INFO@@", json.dumps(json.loads(lies("info18.json")), ensure_ascii=False)).replace("@@EMONAMEN@@", json.dumps(json.loads(lies("emojinamen18.json")), ensure_ascii=False)).replace("@@EMOJI@@", json.dumps(json.loads(lies("emoji18.json")), ensure_ascii=False))
once("// Startbild ausblenden, sobald die App steht\n", js + "// Startbild ausblenden, sobald die App steht\n")
s, n = re.subn(r"Version 1\.7(?!:| -{5}|\.|[,)])", "Version 1.8", s); print("Version", n)
once('id="version" data-build="13"', 'id="version" data-build="14"')
fehlt = sorted({t for t in re.findall(r'_T\("((?:[^"\\]|\\.)*)"\)', s) if json.loads('"' + t + '"') not in liste} - {"Build ", "Deutsch", "English", "Lena", "One Message Secret", "Pause", "🎬 Video"})
fehlt += [t for t in json.loads(lies("info18.json")).values() if t not in liste]
body = s[s.index("<body"):s.index("<script>", s.index("<body"))]
for t in ("Eingebauter Schutz", "Frei", "Zuschneiden", "Drehen", "Einmal", "Rosa", "Türkis", "Weiß", "Erneut prüfen", "Chats ansehen", "Anhören", "Weitere Emojis"):
    if t not in liste: fehlt.append(t)
if fehlt: open("/tmp/fehlt18.txt", "w").write("\n".join(fehlt)); raise SystemExit("ohne Englisch: %d" % len(fehlt))
ids = re.findall(r'\sid="([^"]+)"', body); assert len(ids) == len(set(ids)), "doppelte Kennung"
for n in set(re.findall(r'(?:icon|zeile14|schalt17|imm|auf)\("([a-z0-9]+)"', js)): assert f'id="i-{n}"' in s, "Zeichen fehlt: " + n
blocks = re.findall(r"<script>(.*?)</script>", s, re.S); assert len(blocks) == 6
h = " ".join("'sha256-" + base64.b64encode(hashlib.sha256(b.encode()).digest()).decode() + "'" for b in blocks)
s, n = re.subn(r"script-src (?:'sha256-[A-Za-z0-9+/=]+' ?)+'wasm-unsafe-eval';", f"script-src {h} 'wasm-unsafe-eval';", s); assert n == 1
open(out, "w", encoding="utf-8").write(s)
print("index.html", hashlib.sha256(s.encode()).hexdigest(), len(s))
