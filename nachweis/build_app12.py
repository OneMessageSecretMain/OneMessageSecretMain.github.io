#!/usr/bin/env python3
"""Version 1.2 auf Basis der fertigen 1.1.2-Ausgabe: neues Aussehen.
Schwebende Leiste, neue Profile, Chat mit schwebendem Kopf, Fotos als Raster, Linie „Neue Nachrichten“,
QR-Karte, eigene Schrift (eingebettet, nichts wird nachgeladen). Der Info-Text im Profil ist neu.
Aufruf: build_app12.py <index.html aus build_app111> <ausgabe/index.html>"""
import base64, hashlib, json, os, re, sys
src, out = sys.argv[1:3]
D = os.path.dirname(os.path.abspath(__file__))
s = open(src, encoding="utf-8").read()
def once(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:100]); s = s.replace(old, new)
def span(a, z, new, incl=True):
    """Ersetzt alles von a bis z (z gehört dazu)."""
    global s
    assert s.count(a) == 1, (s.count(a), a[:80]); i = s.index(a); j = s.index(z, i) + (len(z) if incl else 0)
    s = s[:i] + new + s[j:]
def ic(n, c="ic"): return f'<svg class="{c}" aria-hidden="true"><use href="#i-{n}"/></svg>'
NX = ic("next", "ic nx")

# ---------------------------------------------------------------- 1. Aussehen
V = ":is(#_a#_b#_c#_d,html)"
def teile(t, z=","):
    r, d, a = [], 0, ""
    for ch in t:
        if ch in "([": d += 1
        if ch in ")]": d -= 1
        if ch == z and not d: r.append(a); a = ""
        else: a += ch
    return r + [a]
css = re.sub(r"/\*.*?\*/", "", open(os.path.join(D, "app12.css"), encoding="utf-8").read(), flags=re.S)
regeln = []
for sel, body in re.findall(r"([^{}]*)\{([^{}]*)\}", css):
    neu = []
    for x in teile(sel.strip()):
        x = x.strip()
        x = {":DUNKEL": "html:not([data-theme=light])", ":HELL": "html[data-theme=light]", ":GRUEN": "html:not([data-theme=light]):not([data-accent=blue]):not([data-accent=violet]):not([data-accent=orange])", "": "body"}.get(x, x)
        neu.append("html" + V + x[4:] if x.startswith("html") else V + " " + x)
    regeln.append(",".join(neu) + "{" + ";".join(d.strip() + "!important" for d in teile(body, ";") if d.strip()) + "}")
regeln.append(":is(#_a#_b#_c#_d#_e,html) [hidden]{display:none!important}")
LAT = "U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD"
EXT = "U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF"
SCHRIFT = json.load(open(os.path.join(D, "schriften.json"), encoding="utf-8"))["dateien"]
def face(name, datei, w, r):
    b = SCHRIFT[datei]
    return f"@font-face{{font-family:{name};font-weight:{w};font-display:block;src:url(data:font/woff2;base64,{b}) format('woff2');unicode-range:{r}}}"
fonts = ("/* Schriften unter der SIL Open Font License 1.1 (openfontlicense.org): Newsreader, Copyright 2020 The Newsreader Project Authors; Hanken Grotesk, Copyright 2021 The Hanken Grotesk Project Authors; Geist Mono, Copyright 2024 The Geist Project Authors. */\n" +
  "\n".join([face("Titel12", "titel-latin", "440", LAT), face("Titel12", "titel-latin-ext", "440", EXT),
             face("Text12", "text-latin", "100 900", LAT), face("Text12", "text-latin-ext", "100 900", EXT), face("Code12", "code-latin", "450", LAT)]))
once("</style>", "/* ---------- Neues Aussehen (Version 1.2) ---------- */\n" + fonts + "\n" + "\n".join(regeln) + "\n</style>")
once("img-src 'self' data:;", "img-src 'self' data:; font-src data:;")

# ---------------------------------------------------------------- 2. Untere Leiste und Köpfe
span('<nav>\n<button type="button" data-go="chats"', '</nav>', f'''<nav>
<button type="button" id="navset" class="gl rund" aria-label="Einstellungen">{ic("cog")}</button>
<div class="gl mid"><button type="button" data-go="chats" aria-label="Chats" aria-current="page">{ic("chat")}<i class="badge" id="total"></i></button><button type="button" data-go="contacts" aria-label="Kontakte">{ic("users")}</button></div>
<button type="button" id="navme" class="gl rund" aria-label="Profil"><span class="avatar" id="navav" aria-hidden="true"></span></button>
</nav>''')
span('<button id="homeset" type="button"', '</button>', f'<button id="chatplus" class="hplus" type="button" aria-label="Neuer Chat">{ic("plus")}</button>')
span('<button id="fab" type="button"', '</button>', '')
once('$("fab").onclick=()=>openAdd("contact");', '$("chatplus").onclick=()=>openAdd("contact");')
once('<div class="navbar" id="setbar">', '<div class="navbar" id="setbar" hidden>')
once('<button class="mecard" type="button" data-open="account">', '<button class="mecard" type="button" data-open="account" hidden>')
span('{const tabRaw=tab;tab=name=>{', 'vt(b>a?"tabfwd":"tabback",()=>tabRaw(name))}}', '''const ROOT12=["main","account"];
function navUi(){const st=curTab()==="settings",p=curPage();$("home").toggleAttribute("data-sub",st&&!ROOT12.includes(p));
  for(const [id,on] of [["navset",st&&p==="main"],["navme",st&&p==="account"]])if(on)$(id).setAttribute("aria-current","page");else $(id).removeAttribute("aria-current")}
{const raw=tab,tabRaw=name=>{raw(name);navUi()};tab=name=>{const cur=curTab(),a=TABS.indexOf(cur),b=TABS.indexOf(name);if($("home").hidden||a<0||b<0||a===b||name==="settings"||cur==="settings")return tabRaw(name);return vt(b>a?"tabfwd":"tabback",()=>tabRaw(name))}}''')
span('{const pageRaw=page;page=name=>{', '()=>pageRaw(name))}}', '''{const raw=page,pageRaw=name=>{raw(name);navUi()};page=name=>{if($("home").hidden||curTab()!=="settings")return pageRaw(name);const from=curPage(),r=ROOT12.includes(name);if(from===name||r&&ROOT12.includes(from))return pageRaw(name);return vt(r?"back":"fwd",()=>pageRaw(name))}}''')
once('else if(!$("home").hidden&&curTab()==="settings"&&curPage()!=="main"){', 'else if(!$("home").hidden&&curTab()==="settings"&&!ROOT12.includes(curPage())){')
once('''    else if(!$("home").hidden&&curTab()==="settings"){el=document.querySelector('[data-tab="settings"]');mode="set"}\n''', '')
once('else if(m==="set")tab(setFrom||"chats");else page("main")}', 'else{const u=t.querySelector(".up");u?u.click():page("main")}}')
once('paint($("meconav"),me.id);', 'paint($("meconav"),me.id);paint($("navav"),me.id);$("contacts").classList.toggle("kurz",cs.length<20);')

# ---------------------------------------------------------------- 3. Eigenes Profil
i = s.index('<div data-page="account" hidden>'); a = s.index('<div class="group" id="supfpbox"', i)
s = s[:i] + f'''<div data-page="account" hidden>
<div id="mehero"><div id="mepic" aria-hidden="true"></div><button type="button" id="meedit" class="gl12">Bearbeiten</button><div id="metxt"><h1 id="mename"></h1><p id="meinfo"></p></div></div>
<p id="profiledone" role="status"></p>
<div class="bt12"><button type="button" id="myqr" class="x">{ic("qr")}<span>QR-Code</span></button><button type="button" id="myshare" aria-label="ID teilen">{ic("send2")}</button><button type="button" id="mesee" aria-label="So sehen dich andere">{ic("eye")}</button></div>
<div class="grp12"><button type="button" class="z12" id="mykv" aria-label="Deine ID kopieren">{ic("id")}<span>Deine ID</span><b id="mykvv"></b>{ic("copy", "ic cp")}</button><button type="button" class="z12" data-open="konto">{ic("key")}<span>Konto und Sicherung</span>{NX}</button></div>
<button id="copy" type="button" hidden><span id="myid"></span></button><span id="mecount" hidden></span>
</div>
<div data-page="konto" hidden><button class="up" type="button" data-open="account">{ic("back")}Profil</button><h1>Konto und Sicherung</h1>
''' + s[a:]
once('<div id="qrshow" hidden role="dialog"', f'''<div id="pedit" hidden role="dialog" aria-modal="true" aria-label="Profil bearbeiten"><form id="profileform"><div class="pt12"><button type="button" id="pecancel">Abbrechen</button><button id="namesave">Fertig</button></div>
<button id="mypic" type="button" aria-label="Profilbild ändern"><span class="avatar big" id="myavatar"></span><span class="edit">{ic("photo")}</span></button><input id="picfile" type="file" accept="image/*" hidden>
<button id="picdel" type="button" hidden>Bild entfernen</button>
<label class="f12"><small>Name</small><input id="myname" placeholder="Hinzufügen" maxlength="30" autocomplete="off" aria-label="Dein Name"></label>
<label class="f12"><small>Info <span id="myinfon">0/60</span></small><input id="myinfo" placeholder="Zum Beispiel: Nur abends erreichbar" maxlength="60" autocomplete="off" aria-label="Info über dich"></label>
<p class="menote">Bild, Name und Info sehen nur deine Kontakte. Sie werden verschlüsselt verschickt.</p></form></div>
<div id="sosehen" hidden role="dialog" aria-modal="true" aria-label="So sehen dich andere"><div class="pt12"><button type="button" id="seex" aria-label="Schließen">{ic("x")}</button></div><p class="seel">So sehen dich deine Kontakte</p><div class="kopf"><span class="avatar big" id="seeav"></span><div class="kt12"><h1 id="seen"></h1><p id="seei"></p></div></div><p class="menote">Wen du noch nicht angenommen hast, der sieht nur deine ID.</p></div>
<button id="avbig" type="button" hidden aria-label="Bild schließen"><img id="avbigi" alt="Profilbild"></button>
<div id="qrshow" hidden role="dialog"''')
once('const cleanName=s=>String(s||"").replace(', 'const cleanText=(s,n)=>String(s||"").replace(')
once('g,"").trim().slice(0,30);', 'g,"").trim().slice(0,n),cleanName=s=>cleanText(s,30),safeInfo=s=>{const n=cleanText(s,60);return reservedName(n)?"":n};')
# Gruppenbeschreibung: Hier wurden bisher 30 statt 200 Zeichen übernommen.
once('cleanName(g.d).slice(0,200)', 'cleanText(g.d,200)', 2); once('cleanName($("gdescin").value).slice(0,200)', 'cleanText($("gdescin").value,200)')
span('if(name==="account"){showProfile();', 'catch(()=>{})}', 'if(name==="account"){showProfile();$("profiledone").textContent=""}if(name==="konto"){saveState();$("savebox").open=false;if(isSup(me.id))keyFp(myKeyStr()).then(f=>{$("supfp").textContent=f;$("supfpbox").hidden=false}).catch(()=>{})}')
once('if(name==="me"){showProfile();$("profiledone").textContent="";newPic=null}', '')
once('go:()=>{page("account");setTimeout(()=>{const b=$("savebox")', 'go:()=>{page("konto");setTimeout(()=>{const b=$("savebox")')
k = s.index("function showProfile(){"); z = s.index('\n};\n', s.index('$("profileform").onsubmit=async e=>{', k)) + 4
alt = s[k:z]; assert alt.count("function ") <= 5 and "$(\"picdel\").onclick" in alt, alt.count("function ")
s = s[:k] + '''function showProfile(){
  const pr=me.profile||{},pic=pr.g||pr.p;paint($("myavatar"),me.id);paint($("navav"),me.id);$("myname").value=pr.n||"";$("myinfo").value=pr.i||"";infoN();$("picdel").hidden=!pr.p;
  $("mykvv").textContent=me.id.replace(/(.{4})(?=.)/g,"$1 ");$("mename").textContent=pr.n||_T("Ohne Namen");$("mename").classList.toggle("noname",!pr.n);$("myid").textContent=me.id;
  $("meinfo").textContent=pr.i||_T("Info hinzufügen");$("meinfo").classList.toggle("leer12",!pr.i);
  if(pic){const img=document.createElement("img");img.alt="";img.src=pic;$("mepic").replaceChildren(img)}else $("mepic").textContent=[...(pr.n||me.id)].slice(0,1).join("").toUpperCase();
  const n=Object.keys(me.contacts||{}).filter(id=>!(me.blocked||{})[id]).length;$("mecount").textContent=n===1?_T("1 Kontakt"):n+_T(" Kontakte")}
var newPic=null,newBig=null;
// Quadratisch zuschneiden, höchstens px groß und max Zeichen lang. Neu gezeichnet heißt auch: ohne Ort und Kameradaten.
async function avatarPhoto(file,px=400,max=30000){
  const img=await createImageBitmap(file,{imageOrientation:"from-image"}),s=Math.min(img.width,img.height),cv=document.createElement("canvas");let u="";
  for(const [w,q] of [[px,.8],[px,.65],[px,.5],[px*.75,.6],[px*.6,.55],[px*.5,.4]]){
    cv.width=cv.height=Math.round(Math.min(w,s));const x=cv.getContext("2d");x.imageSmoothingQuality="high";x.drawImage(img,(img.width-s)/2,(img.height-s)/2,s,s,0,0,cv.width,cv.height);
    u=cv.toDataURL("image/jpeg",q);if(u.length<=max)break;
  }
  return u;
}
$("mypic").onclick=()=>{picking=Date.now();$("picfile").click()};
$("picfile").addEventListener("cancel",()=>{picking=0});
$("picfile").onchange=async()=>{
  picking=0;const f=$("picfile").files[0];$("picfile").value="";if(!f)return;
  try{newPic=await avatarPhoto(f);newBig=await avatarPhoto(f,900,130000);const img=document.createElement("img");img.alt="";img.src=newPic;$("myavatar").replaceChildren(img);$("picdel").hidden=false}catch(err){fail(err)}
};
$("picdel").onclick=()=>{newPic="";newBig="";$("myavatar").textContent=[...($("myname").value||me.id)].slice(0,2).join("").toUpperCase();$("picdel").hidden=true};
$("profileform").onsubmit=async e=>{
  e.preventDefault();const button=$("namesave"),old=me.profile||{},n=cleanName($("myname").value),i=cleanText($("myinfo").value,60);$("error").textContent="";
  if(newPic===null&&n===(old.n||"")&&i===(old.i||""))return editClose();
  if(!isSup(me.id)&&reservedName(n))return fail(new Error(_T("Dieser Name ist für den Kundendienst reserviert. Bitte nimm einen anderen.")));
  if(!isSup(me.id)&&reservedName(i))return fail(new Error(_T("Dieser Info-Text ist für den Kundendienst reserviert. Bitte schreib etwas anderes.")));
  button.disabled=true;const p=newPic===null?old.p||"":newPic,g=newPic===null?old.g||"":newBig;
  me.profile={n,p,...(i?{i}:{}),...(g?{g}:{}),v:randomId()};save();editClose();list();
  // Gleich an alle schicken, mit denen schon geschrieben wurde.
  let k=0;
  for(const id of Object.keys(me.contacts).filter(x=>!(me.blocked||{})[x]&&!(me.pending||{})[x]&&((me.chats||{})[x]||Object.values(me.groups||{}).some(g=>g.members.includes(x))))){
    try{await shareProfile(await pair(id));k++}catch{}
  }
  done(_T("Gespeichert")+(k?_T(" und an ")+k+(k===1?_T(" Kontakt"):_T(" Kontakte"))+_T(" geschickt."):"."));
  button.disabled=false;
};
''' + s[z:]
once('$("myname").addEventListener("input",meDirty);\n', '')
once('PROFILE+JSON.stringify({n:pr.n||"",p:pr.p||"",', 'PROFILE+JSON.stringify({n:pr.n||"",p:pr.p||"",...(pr.i?{i:pr.i}:{}),')
once('profile={n:typeof x.n==="string"?cleanName(x.n):"",', 'profile={n:typeof x.n==="string"?cleanName(x.n):"",i:typeof x.i==="string"?cleanText(x.i,60):"",')
once('x={n:isSup(id)?x.n:safeName(x.n),p:x.p};', 'x={n:isSup(id)?x.n:safeName(x.n),p:x.p,...(x.i&&(isSup(id)||safeInfo(x.i))?{i:cleanText(x.i,60)}:{})};')
once('if(old.n===x.n&&old.p===x.p)return false;', 'if(old.n===x.n&&old.p===x.p&&(old.i||"")===(x.i||""))return false;')
once('/></svg></i><span>Passwort ändern<small>Unter Profil und Konto</small></span>', '/></svg></i><span>Passwort ändern<small>Im Profil unter „Konto und Sicherung“</small></span>')
j = s.index('Unter Profil und Konto</small>') if 'Unter Profil und Konto</small>' in s else -1; assert j < 0
j = s.index('Im Profil unter „Konto und Sicherung“</small>'); o = s.rindex('data-open="account"', 0, j); assert j - o < 400
s = s[:o] + 'data-open="konto"' + s[o + len('data-open="account"'):]

# ---------------------------------------------------------------- 4. Kontakt
i = s.index('<div class="profile"><span class="avwrap">'); z = s.index('<div id="secbox" hidden>', i)
s = s[:i] + f'''<div class="kopf"><span class="avwrap"><span class="avatar big" id="infoavatar"></span><span id="pbadge" hidden>{ic("check")}</span></span><div class="kt12"><h1 id="infoname"></h1><p id="infotext" hidden></p><p id="gdesc" hidden></p><p id="infoid"></p><div id="okline" hidden>{ic("check")}<span></span></div></div><button type="button" id="pid" class="pid" hidden><span id="pidv"></span></button><div class="trust" id="trust" role="img"><i></i><i></i><i></i></div><div id="chips"></div></div>
<div class="bt12"><button id="qmsg" type="button" class="x">{ic("chat")}Nachricht</button><button id="imute" type="button">{ic("mute")}<span></span></button><button id="qfind" type="button" aria-label="Im Chat suchen">{ic("search")}</button><button id="qcopy" type="button" hidden><span>ID kopieren</span></button></div>
<div class="grp12" id="kvbox"><button type="button" class="z12" id="kvtrust" aria-expanded="false" aria-controls="secbox">{ic("shield")}<span>Sicherheit</span><b class="sect" id="sect"></b><b class="trust sm" id="trust2"><i></i><i></i><i></i></b>{NX}</button><label class="z12" id="ttlrow">{ic("timer")}<span>Selbstlöschen</span>@TTL@</label><label class="z12" id="nickbox">{ic("pen")}<span>Eigener Name</span><input id="nick" placeholder="Hinzufügen" maxlength="30" autocomplete="off" aria-label="Eigener Name"><button id="nicksave" type="button">Speichern</button></label><button type="button" class="z12" id="kvid" aria-label="ID kopieren">{ic("id")}<span>ID</span><b id="kvidv"></b></button><div class="z12" id="kvpn" hidden><span>Profilname</span><b id="kvpnv"></b></div></div>
<div class="group" id="idrow" hidden><small id="idval"></small><button id="idcopy" type="button">Kopieren</button></div>
''' + s[z:]
ttl = re.search(r'<select id="ttl".*?</select>', s, re.S).group(0)
span('<h2>Dieser Chat</h2>', 'Speichern</button></div></div>\n', '')
once('@TTL@', ttl); assert s.count('id="ttl"') == 1 and s.count('id="nick"') == 1
once('<div id="mediabox" hidden><h2>Fotos <small id="mediacount"></small></h2><div id="media"></div></div>', '<div id="mediabox" hidden><h2>Fotos <small id="mediacount"></small></h2><div id="media"></div><button type="button" id="mediaall" class="textbtn" hidden>Alle anzeigen</button></div>')
i = s.index('<h2>Aktionen</h2>\n<div class="group acts">'); z = s.index('<div id="abuse"', i)
s = s[:i] + f'''<div class="grp12 acts12"><button id="accept" type="button" class="z12"><i class="zi">{ic("check")}</i><span>Anfrage annehmen</span></button><button id="archchat" type="button" class="z12"><i class="zi">{ic("box")}</i><span>Chat archivieren</span></button><button id="clearchat" type="button" class="z12"><i class="zi">{ic("trash")}</i><span>Chat leeren</span></button><button id="blockrep" type="button" class="z12 rot"><i class="zi">{ic("ban")}</i><span>Blockieren oder melden</span></button><button id="leave" type="button" class="z12 rot"><i class="zi">{ic("exit")}</i><span>Gruppe verlassen</span></button></div>
<div hidden><button id="block" type="button"><span>Blockieren</span></button><button id="reportuser" type="button"><span>Melden</span></button></div>
''' + s[z:]
once('$("trust").hidden=!!group;$("kvbox").hidden=!!group;', '''$("trust").hidden=!!group;$("kvtrust").hidden=$("kvid").hidden=$("blockrep").hidden=!!group;
  {const ii=!group&&!(me.pending||{})[c.id]&&((me.profiles||{})[c.id]||{}).i||"";$("infotext").textContent=ii;$("infotext").hidden=!ii}
  $("okline").hidden=!!group||!tk;$("okline").classList.toggle("warn",lv<3);$("okline").firstChild.firstChild.setAttribute("href",lv===3?"#i-check":"#i-shield");$("okline").lastChild.textContent=lv===3?_T("Gegenseitig geprüft"):["",_T("Nicht geprüft"),tOk?_T("Im Chat bestätigt"):keyMoved(c,c.id)?_T("Schlüssel geändert"):vDue(c.id)?_T("Neu prüfen"):_T("Teilweise geprüft")][lv];
  $("blockrep").lastChild.textContent=(me.blocked||{})[c.id]?_T("Blockiert: aufheben oder melden"):_T("Blockieren oder melden");''')
once('$("imute").querySelector("span").textContent=muted?_T("Laut"):_T("Stumm");', '$("imute").setAttribute("aria-label",muted?_T("Laut"):_T("Stumm"));$("imute").setAttribute("aria-pressed",String(muted));')
once('$("media").replaceChildren(...pics.slice(0,30).map(', '$("mediaall").hidden=c.allPics||pics.length<=8;$("media").replaceChildren(...pics.slice(0,c.allPics?30:8).map(')
once('$("infoavatar").onclick=()=>{const c=open,g=c&&c.gid&&me.groups[c.gid];if(!isAdm(g,me.id))return;', '$("infoavatar").onclick=()=>{const c=open,g=c&&c.gid&&me.groups[c.gid],im=$("infoavatar").querySelector("img");if(!isAdm(g,me.id)){if(im)avBig(im.src);return}')

# ---------------------------------------------------------------- 5. Chat
once('<div id="replybar" hidden>', '<div id="unten">\n<div id="replybar" class="bar12" hidden>')
for b in ("vbar", "joinbar", "firstbar", "reqbar"): once(f'<div id="{b}" hidden>', f'<div id="{b}" class="bar12" hidden>')
z = s.index('</form>\n</section>', s.index('<form id="send">')); s = s[:z] + '</form>\n</div>' + s[z + 7:]
once('me.unread={...me.unread,[target]:0};delete previews[target];', 'const neu12=(me.unread||{})[target]||0;me.unread={...me.unread,[target]:0};delete previews[target];')
once('marked:new Set(),bubbles:new Map()};$("text").value=', 'marked:new Set(),bubbles:new Map(),neu:neu12};$("text").value=')
once('c.shown=true;c.pin=true;c.below=0;box.scrollTop=box.scrollHeight;downBtn(c);return}', 'c.shown=true;c.pin=true;c.below=0;if(!neuLinie(c))box.scrollTop=box.scrollHeight;downBtn(c);return}')
once('  daySeps();settle(c);', '  daySeps();fotoRaster();settle(c);')

# ---------------------------------------------------------------- 6. QR-Karte
once('<h1 id="qrtitle"></h1><p id="qrsub"></p><div class="qrbox" id="qrbox"></div><p id="qrid"></p><p id="qrnote"></p><div class="qracts">',
     '<div id="qrkarte"><span class="avatar" id="qrav" hidden></span><h1 id="qrtitle"></h1><div class="qrbox" id="qrbox"></div><p id="qrid"></p></div><p id="qrsub"></p><p id="qrnote"></p><div class="qracts">')
once('{id="",note="",share=null,scan=null}={}){', '{id="",note="",share=null,scan=null,av=""}={}){$("qrav").hidden=!av;if(av)paint($("qrav"),av);')
once('$("qrid").textContent=id;$("qrnote")', '$("qrid").textContent=id.replace(/(.{4})(?=.)/g,"$1 ");$("qrnote")')
once('showQr(_T("Mein QR-Code"),', 'showQr((me.profile||{}).n||_T("Mein QR-Code"),')
once('{id:me.id,note:_T("Wer ihn scannt,', '{id:me.id,av:me.id,note:_T("Wer ihn scannt,')
once('Stattdessen scannen</button>', 'Scannen</button>')

# ---------------------------------------------------------------- 7. Texte
for a, b in [("Dort Einstellungen → Profil und Konto → „Auf neues Handy umziehen“.", "Dort Profil → Konto und Sicherung → „Auf neues Handy umziehen“."),
             ("Löschen kannst du alles selbst unter Profil und Konto → ID löschen.", "Löschen kannst du alles selbst im Profil unter Konto und Sicherung → ID löschen.")]:
    once(a, b, 2)
once("There, open Settings → Profile and account →", "There, open Profile → Account and backup →")
T = {
 "Konto und Sicherung": "Account and backup", "Profil": "Profile", "Bearbeiten": "Edit", "Fertig": "Done", "Abbrechen": "Cancel",
 "So sehen dich andere": "How others see you", "So sehen dich deine Kontakte": "How your contacts see you",
 "Wen du noch nicht angenommen hast, der sieht nur deine ID.": "Anyone you have not accepted yet only sees your ID.",
 "Profil bearbeiten": "Edit profile", "Bild entfernen": "Remove picture", "Bild schließen": "Close picture", "Info": "Info", "Info über dich": "About you",
 "Info hinzufügen": "Add info", "Zum Beispiel: Nur abends erreichbar": "For example: Only available in the evening",
 "Bild, Name und Info sehen nur deine Kontakte. Sie werden verschlüsselt verschickt.": "Only your contacts see your picture, name and info. They are sent encrypted.",
 "Dieser Info-Text ist für den Kundendienst reserviert. Bitte schreib etwas anderes.": "This info text is reserved for support. Please write something else.",
 "Im Profil unter „Konto und Sicherung“": "In your profile under “Account and backup”",
 "Alle anzeigen": "Show all", "Neue Nachrichten": "New messages", "Scannen": "Scan", "ID": "ID",
 "Blockieren oder melden": "Block or report", "Blockiert: aufheben oder melden": "Blocked: unblock or report", "Melden": "Report",
 "Blockieren heißt: Du bekommst nichts mehr von dieser ID. Melden geht an den Entwickler.": "Blocking means you no longer receive anything from this ID. Reports go to the developer.",
}
m = re.search(r'"Falsche PIN\.":"[^"]*",', s); assert m
J = lambda x: json.dumps(x, ensure_ascii=False)
s = s[:m.end()] + "".join(J(a) + ":" + J(b) + "," for a, b in T.items() if J(a) + ":" not in s) + s[m.end():]

# ---------------------------------------------------------------- 8. Neuer Code
once('// Startbild ausblenden, sobald die App steht\n', open(os.path.join(D, "app12.js"), encoding="utf-8").read() + '// Startbild ausblenden, sobald die App steht\n')
blocks = re.findall(r"<script>(.*?)</script>", s, re.S); assert len(blocks) == 6
hashes = " ".join("'sha256-" + base64.b64encode(hashlib.sha256(b.encode()).digest()).decode() + "'" for b in blocks)
s, n = re.subn(r"script-src (?:'sha256-[A-Za-z0-9+/=]+' ?)+'wasm-unsafe-eval';", f"script-src {hashes} 'wasm-unsafe-eval';", s); assert n == 1
open(out, "w", encoding="utf-8").write(s)
print("index.html", hashlib.sha256(s.encode()).hexdigest(), len(s))
