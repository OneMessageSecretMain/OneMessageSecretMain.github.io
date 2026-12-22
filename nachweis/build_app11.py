#!/usr/bin/env python3
"""App-Umbau für Version 1.1: alle Server-Anfragen laufen verschlüsselt über Server A (Vermittler) zu Server B.
Eingabe ist die fertige index.html aus build_app.py (gleiche Version/Build).
Aufruf: build_app11.py <index.html> <hpke.js> <ausgabe/index.html> <vermittler-url> <gateway-schluessel.json>
gateway-schluessel.json = öffentlicher Teil aus dem Schlüssel-Werkzeug: {"v":"oms-gateway-1","kid":..,"x":".."}"""
import base64, hashlib, json, re, sys

src, hp, out, RELAY, PUBF = sys.argv[1:6]
s = open(src, encoding="utf-8").read()
OMX = open(hp, encoding="utf-8").read()
pub = json.loads(open(PUBF, encoding="utf-8").read())
assert pub.get("v") == "oms-gateway-1" and isinstance(pub.get("kid"), int) and 0 <= pub["kid"] < 256
assert re.fullmatch(r"[A-Za-z0-9_-]{43}", pub["x"]), "öffentlicher Schlüssel ungültig"
assert len(base64.urlsafe_b64decode(pub["x"] + "=")) == 32
RELAY = RELAY.rstrip("/")
assert re.fullmatch(r"https://[a-z0-9.-]+\.workers\.dev|http://127\.0\.0\.1:\d+|https://[a-z0-9.-]+", RELAY), RELAY
assert "gw-" not in RELAY

def once(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:80]); s = s.replace(old, new)

# 1. Server-Adressen und Schlüssel ersetzen
m = re.search(r'const URL_BASE="(https://[a-z0-9]+\.supabase\.co)/rest/v1/";\nconst PUSH_URL="[^"]+";\nconst KEY="[^"]+";\n', s)
assert m, "Server-Konstanten nicht gefunden"
SUPA = m.group(1)
new_consts = (f'// Version 1.1: Die App spricht nur noch mit Server A (Vermittler). Der sieht die IP-Adresse, aber nur\n'
              f'// verschlüsselte Bytes. Nur Server B kann sie öffnen, und der sieht nie die echte IP-Adresse.\n'
              f'const RELAY="{RELAY}";\n'
              f'const GW_KID={pub["kid"]},GW_PKB=Uint8Array.from(atob("{pub["x"]}".replace(/-/g,"+").replace(/_/g,"/")+"="),c=>c.charCodeAt(0));\n'
              + OMX.strip() + "\n")
s = s[:m.start()] + new_consts + s[m.end():]

# 2. api() über den Vermittler
API_OLD = '''async function api(name,args,again){
  const r=await fetch(URL_BASE+"rpc/"+name,{method:"POST",cache:"no-store",
    headers:{apikey:KEY,"Content-Type":"application/json"},body:JSON.stringify(args)})
    .catch(()=>{throw new Error("Keine Verbindung zum Server.")});
  if(!r.ok){const info=await r.json().catch(()=>({}));
    if(/Anmeldung/i.test(info.message||"")&&!again&&args&&"p_token" in args&&name!=="chain_setup"&&name!=="login"&&me&&me.chain){const t=await reauth().catch(()=>null);if(t&&t!==args.p_token)return api(name,{...args,p_token:t},true)}
    if(/Anmeldung/i.test(info.message||"")&&name!=="get_key"&&name!=="login"&&name!=="chain_setup")goneCheck();throw new Error("Server-Fehler "+r.status+_T(" bei ")+name+": "+(info.message||_T("keine Angabe")))}
  const t=await r.text();return t?JSON.parse(t):null;
}'''
API_NEW = '''// Gruppen für Server A (er sieht nur die Gruppe, nicht die Funktion). Server B prüft, dass sie stimmt.
const RELAY_CLS={register:"register",login:"login",olm_claim2:"claim",pin_unlock2:"pin",inbox_put2:"put","@herkunft":"probe"};
let byeTok=null,byeReq=null;
async function relayCall(name,args,opt){
  const pt=new TextEncoder().encode(JSON.stringify({f:name,a:args||{},...(opt&&opt.w?{w:1}:{})}));
  const s=await OMX.seal(GW_PKB,GW_KID,pt);
  const r=await fetch(RELAY+"/r/"+(RELAY_CLS[name]||"read"),{method:"POST",cache:"no-store",credentials:"omit",referrerPolicy:"no-referrer",
    headers:{"Content-Type":"text/plain"},body:s.req}).catch(()=>{throw new Error("Keine Verbindung zum Server.")});
  if(!r.ok){if(r.status===429)throw new Error("Zu viele Anfragen, bitte später nochmal");throw new Error("Server-Fehler "+r.status+_T(" bei ")+name+": "+_T("Vermittler"))}
  let o=null;try{o=JSON.parse(new TextDecoder().decode(await s.open(new Uint8Array(await r.arrayBuffer()))))}catch{}
  if(!o||typeof o.s!=="number"||typeof o.b!=="string")throw new Error("Antwort vom Server ungültig");
  // Abmelden beim Sperren muss sofort losgehen (ohne Warten auf die Verschlüsselung): schon vorbereiten.
  if(token&&mySid&&byeTok!==token){const t=token;byeTok=t;byeReq=null;OMX.seal(GW_PKB,GW_KID,new TextEncoder().encode(JSON.stringify({f:"logout",a:{p_id:mySid,p_token:t}}))).then(x=>{if(byeTok===t)byeReq=x.req}).catch(()=>{})}
  return {status:o.s,ok:o.s>=200&&o.s<300,text:o.b,du:r.headers.get("x-om-du")};
}
async function api(name,args,again,opt){
  const r=await relayCall(name,args,opt);
  if(!r.ok){let info={};try{info=JSON.parse(r.text)||{}}catch{}
    if(/Anmeldung/i.test(info.message||"")&&!again&&args&&"p_token" in args&&name!=="chain_setup"&&name!=="login"&&me&&me.chain){const t=await reauth().catch(()=>null);if(t&&t!==args.p_token)return api(name,{...args,p_token:t},true,opt)}
    if(/Anmeldung/i.test(info.message||"")&&name!=="get_key"&&name!=="login"&&name!=="chain_setup")goneCheck();throw new Error("Server-Fehler "+r.status+_T(" bei ")+name+": "+(info.message||_T("keine Angabe")))}
  return r.text?JSON.parse(r.text):null;
}
// IP-Prüfung (einmal pro Start): Server B sagt, welche Adressen bei ihm ankommen. Ist die eigene dabei,
// stimmt die Einrichtung von Server A nicht, und die App warnt dauerhaft.
let ipChecked=false;
async function ipCheck(){
  let r,o;try{r=await relayCall("@herkunft",{});o=JSON.parse(r.text)}catch{ipChecked=false;return}
  const du=(r.du||"").trim(),seen=Array.isArray(o&&o.seen)?o.seen.join(",").split(/[\\s,]+/):[];
  if(du&&seen.includes(du)&&!$("ipwarn")){const d=document.createElement("div");d.id="ipwarn";d.setAttribute("role","alert");
    d.style.cssText="position:fixed;top:0;left:0;right:0;z-index:99999;background:#b00020;color:#fff;padding:10px 14px;font:600 14px system-ui;text-align:center";
    d.textContent=_T("Achtung: Server B sieht deine IP-Adresse. Server A ist falsch eingerichtet. Bitte dem Betreiber melden.");document.body.append(d)}
}'''
once(API_OLD, API_NEW)

# 3. Benachrichtigungs-Dienst über den Vermittler
once('''async function pushCall(body){
  const r=await fetch(PUSH_URL,{method:"POST",cache:"no-store",headers:{apikey:KEY,"Content-Type":"application/json"},body:JSON.stringify(body)})
    .catch(()=>null);
  if(!r||!r.ok)throw new Error(_T("Der Benachrichtigungs-Dienst antwortet nicht")+(r?_T(" (Fehler ")+r.status+")":"")+".");
  return r.json();
}''', '''async function pushCall(body){
  const r=await relayCall("@notify",body).catch(()=>null);
  if(!r||!r.ok)throw new Error(_T("Der Benachrichtigungs-Dienst antwortet nicht")+(r?_T(" (Fehler ")+r.status+")":"")+".");
  return JSON.parse(r.text);
}''')

# 4. Abmelden beim Sperren: vorbereitete Anfrage sofort abschicken
once('''function logoutNow(){try{if(me&&me.chain&&me.chain.ok&&token&&mySid)fetch(URL_BASE+"rpc/logout",{method:"POST",keepalive:true,headers:{apikey:KEY,"Content-Type":"application/json"},body:JSON.stringify({p_id:mySid,p_token:token})}).catch(()=>{})}catch{}}''',
     '''function logoutNow(){try{if(me&&me.chain&&me.chain.ok&&token&&mySid&&byeReq&&byeTok===token)fetch(RELAY+"/r/read",{method:"POST",keepalive:true,credentials:"omit",referrerPolicy:"no-referrer",headers:{"Content-Type":"text/plain"},body:byeReq}).catch(()=>{})}catch{}}''')

# 5. Wartende Abfrage: nur der regelmäßige Abruf wartet beim Server, alle anderen Abrufe antworten sofort
once('async function pull(){\n  let rows=await api("inbox_take",auth());', 'async function pull(w){\n  let rows=await api("inbox_take",auth(),false,w?{w:1}:undefined);')
once('async function fetchNew(){\n  const changed=await pull(),c=open;', 'async function fetchNew(w){\n  const changed=await pull(w),c=open;')
once('''  if(!busy){busy=true;await fetchNew().catch(fail);busy=false}
  clearTimeout(timer);timer=setTimeout(poll,1800+Math.random()*2400); // unregelmäßig, damit kein festes Muster entsteht''',
     '''  if(!ipChecked){ipChecked=true;ipCheck()}
  let ok=true;
  if(!busy){busy=true;await fetchNew(true).catch(e=>{ok=false;fail(e)});busy=false}
  // Version 1.1: Der Server wartet bis zu 25 Sekunden auf neue Post und antwortet sofort, wenn etwas kommt.
  // Danach kurz und unregelmäßig Pause. Bei Fehlern länger warten, damit nichts im Kreis fragt.
  clearTimeout(timer);timer=setTimeout(poll,ok?300+Math.random()*900:5000+Math.random()*5000);''')

# 9. Sicherheitsnummer mit Signaturschlüssel (Fund aus der Zweitprüfung vom 22.12.2026):
#    sk prüft Einmal- und Quanten-Schlüssel, steckte aber nicht in Sicherheitsnummer, QR, Einladung, Kundendienst-Fingerabdruck.
once('async function vcode(a,b){', """// Version 1.1: Zur Identität gehört auch der Signaturschlüssel (sk). Er prüft Einmal- und Quanten-Schlüssel, darum steckt er
// jetzt in Sicherheitsnummer, Prüfcodes, QR-Code, Einladungs-Links und Kundendienst-Fingerabdruck. Tauscht der Server ihn aus, fällt das beim Prüfen auf.
function myKeyStr(){return me.pub+"|"+acct.identity_key()+"|"+acct.signing_key()}
function keyStrOf(id,k){if(!k||typeof k.sk!=="string"||!k.sk)throw new Error("Schlüssel unvollständig");return me.contacts[id]+"|"+k.ik+"|"+k.sk}
async function vcode(a,b){""")
once('mine=me.pub+"|"+acct.identity_key(),theirs=me.contacts[id]+"|"+k.ik;', 'mine=myKeyStr(),theirs=keyStrOf(id,k);')
once('keyFp(me.pub+"|"+acct.identity_key())', 'keyFp(myKeyStr())', 3)
once('keyPrint(me.pub+"|"+acct.identity_key())', 'keyPrint(myKeyStr())')
once('const p=c.peers[0],ik=(await olmKeys(c.id,p.sid)).ik;', 'const p=c.peers[0],pk=await olmKeys(c.id,p.sid);')
once('keyPrint(me.contacts[c.id]+"|"+ik)', 'keyPrint(keyStrOf(c.id,pk))')
once('keyFp(me.contacts[id]+"|"+k.ik)', 'keyFp(keyStrOf(id,k))')
once('keyFp(me.contacts[owner]+"|"+k.ik)', 'keyFp(keyStrOf(owner,k))')
once('keyFp(me.contacts[c.id]+"|"+(await olmKeys(c.id,p.sid)).ik)', 'keyFp(keyStrOf(c.id,await olmKeys(c.id,p.sid)))')
assert s.count('+"|"+acct.identity_key()') == 1 and not re.search(r'\+"\|"\+[^;]{0,40}\.ik\)', s)
# Einmalig beim ersten Start von 1.1: alte Prüfungen (ohne sk) gelten nicht mehr, ohne falschen Alarm „Schlüssel geändert“.
once("  if(!ipChecked){ipChecked=true;ipCheck()}", """  if(!ipChecked){ipChecked=true;ipCheck()}
  if(me&&me.fpv!==2){const had=Object.keys(me.verified||{}).length+Object.keys(me.tofu||{}).length;me.verified={};me.vby={};me.vtime={};me.tofu={};me.tby={};me.fpv=2;save();if(had)toast(_T("Neue, sicherere Sicherheitsnummern: Bitte prüft eure Kontakte noch einmal gegenseitig."))}""")
m = re.search(r'"Falsche PIN\.":"[^"]*",', s); assert m
s = s[:m.end()] + json.dumps("Neue, sicherere Sicherheitsnummern: Bitte prüft eure Kontakte noch einmal gegenseitig.", ensure_ascii=False) + ":" + json.dumps("New, safer safety numbers: please verify your contacts with each other again.") + "," + s[m.end():]

# 6. Englische Texte
m = re.search(r'"Falsche PIN\.":"[^"]*",', s); assert m
s = s[:m.end()] + json.dumps("Achtung: Server B sieht deine IP-Adresse. Server A ist falsch eingerichtet. Bitte dem Betreiber melden.", ensure_ascii=False) + ":" \
    + json.dumps("Warning: server B can see your IP address. Server A is set up incorrectly. Please tell the operator.") + "," \
    + json.dumps("Vermittler", ensure_ascii=False) + ":" + json.dumps("relay") + "," + s[m.end():]

# 7. CSP: nur noch der Vermittler, Supabase gar nicht mehr erreichbar
once(f"connect-src {SUPA} 'self';", f"connect-src {RELAY} 'self';")
assert "supabase.co" not in s.replace("in Supabase", "").replace("„notify“", ""), [x.start() for x in re.finditer("supabase.co", s)][:3]
assert "URL_BASE" not in s and "PUSH_URL" not in s and "apikey" not in s and "sb_publishable" not in s

# 8. Prüfsummen der Skripte neu berechnen
blocks = re.findall(r"<script>(.*?)</script>", s, re.S); assert len(blocks) == 6
hashes = " ".join("'sha256-" + base64.b64encode(hashlib.sha256(b.encode()).digest()).decode() + "'" for b in blocks)
s, n = re.subn(r"script-src (?:'sha256-[A-Za-z0-9+/=]+' ?)+'wasm-unsafe-eval';", f"script-src {hashes} 'wasm-unsafe-eval';", s); assert n == 1
open(out, "w", encoding="utf-8").write(s)
print("index.html", hashlib.sha256(s.encode()).hexdigest())
