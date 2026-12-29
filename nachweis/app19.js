// ---------- Version 1.9: Ablenk-Passwort und zweiter Bereich ----------
// Der zweite Bereich ist eine zweite, ganz normale ID mit eigenem Tresor (me.zw) und eigener Chat-Datenbank.
// me.zw gibt es bei JEDEM, auch ohne Ablenk-Passwort: Dann steht dort Zufall in derselben Form und Größe.
// Ob einer eingerichtet ist, steht nur im verschlüsselten Tresor des Hauptbereichs (me.zwA, me.zwN, me.zwS).
const zufall19=n=>{const u=new Uint8Array(n);for(let i=0;i<n;i+=65536)crypto.getRandomValues(u.subarray(i,Math.min(n,i+65536)));return u};
const hell19=n=>({salt:b64(rnd(16)),iv:b64(rnd(12)),locked:b64(rnd(n))});
function zwLeer19(){const n=me&&typeof me.locked==="string"?un64(me.locked).length:300;return {n:b64(rnd(16)),...hell19(n),kdf:"a2",pz:hell19(n),vault:{v:1,n:b64(rnd(24)),c:b64big(zufall19(65536+16))}}}
const zwDa19=()=>!!(me&&!raum&&me.zwA&&me.zw&&me.zw.n===me.zwN&&me.zwS);
async function zu19(secret,code){const salt=rnd(16),iv=rnd(12);return {salt:b64(salt),iv:b64(iv),locked:b64(await crypto.subtle.encrypt({name:"AES-GCM",iv},await pwKey(code,salt),enc.encode(JSON.stringify(secret))))}}
async function auf19(q,code){try{return JSON.parse(dec.decode(await crypto.subtle.decrypt({name:"AES-GCM",iv:un64(q.iv)},await pwKey(code,un64(q.salt)),un64(q.locked))))}catch{return null}}
const hatZw19=()=>!raum&&!priv&&me&&me.zw&&me.zw.vault&&typeof me.zw.salt==="string";
// Ab hier ist der zweite Bereich "die App". Der Hauptbereich bleibt verschlossen und wird nur noch unverändert mitgeschrieben.
async function wechsel19(secret){
  haupt=me;raum=1;VK=null;dbp=null;lastInfo={};me=me.zw;
  try{await enter(secret)}catch(e){location.reload();throw e}
  look();bioView();qView();
}
{const u0=unlock;unlock=async function(pw){
  try{return await u0(pw)}catch(e){
    if(priv||!e||e.message!==_T("Falsches Passwort."))throw e;
    if(hatZw19()){const s=await auf19(me.zw,pw);if(s&&s.jwk)return await wechsel19(s)}
    if(await rechnung19(pw))return;
    throw e;
  }}}
// PIN: Der zweite Bereich wird nur auf dem Gerät geprüft, damit dabei keine Versuche der echten PIN verbraucht werden.
{const p0=pinGo;pinGo=async function(){
  const code=pinBuf;
  if(hatZw19()&&me.zw.pz&&code.length>=6&&wrongWait()<=0){
    const s=await auf19(me.zw.pz,code);
    if(s&&s.jwk){pinBuf="";pinDots();try{await wechsel19(s)}catch(e){fail(e)}return}
    if(pinBuf!==code)return;
  }
  return p0()}}
// ---------- Der Rechner ist weg: Die alte geheime Rechnung öffnet die App weiter, bis eine PIN gewählt ist ----------
const norm19=s=>String(s).replace(/[\s=]/g,"").replace(/[*xX]/g,"×").replace(/[\/:]/g,"÷").replace(/[-–]/g,"−").replace(/,/g,".");
async function rechnung19(t){
  if(raum||!me||!me.q||me.q.mode!=="calc"||(me.calcFails||0)>=10)return false;
  const x=norm19(t);if(!/^[0-9.+−×÷]{6,30}$/.test(x))return false;
  if(me.q.v===2&&await quickTag(x,me.q.salt)!==me.q.tag)return false;
  try{await enter(await readQuick(x))}catch(e){if(priv)return true;if(e&&(e.netz||e.offline))throw e;me.calcFails=(me.calcFails||0)+1;save();return false}
  upgradeQuick(x);return true;
}
function rechnerWeg19(){
  if(raum||!me.q||me.q.mode!=="calc"||me.k19)return;me.k19=1;save();
  fenster14(_T("Der Taschenrechner wurde entfernt"),null,nkA(_T("Deine bisherige Rechnung und dein Passwort öffnen die App weiterhin. Du gibst sie jetzt auf dem normalen Sperrbildschirm ein. Bequemer ist eine PIN.")),
    knopf16(_T("PIN festlegen"),"nka16",()=>{fensterZu14();tab("settings");page("security");setTimeout(()=>{const q=$("qmode");q.value="pin";q.dispatchEvent(new Event("change",{bubbles:true}));syncPicks();zeigStelle(q.closest(".row"))},380)}),knopf16(_T("Später"),"nkz16",()=>fensterZu14()));
}
// ---------- Nach dem Entsperren ----------
function leereDb19(){try{const r=indexedDB.open("onemessage-2",1);r.onupgradeneeded=()=>dbNeu19(r.result);r.onsuccess=()=>r.result.close()}catch{}}
{const e0=enter;enter=async function(...a){const r=await e0.apply(this,a);if(!priv)return r;
  if(!raum){
    if(!me.zw||!me.zw.vault||!me.zw.pz){me.zw=zwLeer19();delete me.zwA;delete me.zwN;delete me.zwS;zwNeu=true;save();flushSave();zwNeu=false;leereDb19()}
    else if(me.zwA&&me.zw.n!==me.zwN){delete me.zwA;delete me.zwN;delete me.zwS;save()}
    if(zwDa19()&&me.zw.vault.n!==me.zwV){me.zwV=me.zw.vault.n;me.zwT=Date.now();save()}
    setTimeout(()=>{if(priv&&!raum)rechnerWeg19()},900);
  }
  zwUi19();return r}}
// Ein Notfall-Kontakt kann auch dann löschen, wenn gerade der zweite Bereich offen ist.
async function wache19(){
  const p=raum&&haupt&&haupt.nkp;if(!p||dicht||!Array.isArray(p.l)||!p.l.length)return;
  let r=null;try{r=await api("nk_check",{p_slots:p.l.map(x=>x[0])})}catch{return}
  if(Array.isArray(r)&&await nkWahr(p,r))await panicWipe();
}
setInterval(()=>{if(raum)wache19()},60000);addEventListener("online",()=>{if(raum)wache19()});
{const h0=window.nkHinten;window.nkHinten=()=>{h0();wache19()}}
{const w0=wechsel19;wechsel19=async function(s){await w0(s);wache19()}}
// ID im zweiten Bereich gibt es nicht mehr: nur diesen Bereich entfernen, nie den Hauptbereich.
{const g0=$("gonego").onclick;$("gonego").onclick=async()=>{
  if(!raum)return g0();
  if(!await confirmBox({title:_T("Diese ID entfernen?"),text:_T("Die ID, ihre Chats und Kontakte werden hier gelöscht. Das lässt sich nicht rückgängig machen."),ok:_T("Entfernen"),type:me.id}))return;
  zwWeg19(NATIV19?haupt:load()||haupt);location.reload();
}}
function zwWeg19(h){
  clearTimeout(saveT);saveT=0;VK=null;raum=0;haupt=null;me=h;me.zw=zwLeer19();zwNeu=true;writeStore(me);dicht=true;
  (async()=>{try{(await idb()).close()}catch{}try{indexedDB.deleteDatabase("onemessage-2")}catch{}})();
}
// ---------- Einstellungen, die im zweiten Bereich anders laufen ----------
{const b0=bioView;bioView=function(){b0();if(raum)setTimeout(()=>{$("biorow").hidden=true},60)}}
{const p0=pushOn;pushOn=async function(){if(raum)throw new Error(_T("Benachrichtigungen lassen sich zurzeit nicht einschalten."));return p0()}}
{const q0=qView;qView=function(){q0();if(me.q&&me.q.mode==="calc"){$("qmode").value="pw";syncPicks()}}}
// Der Sperrbildschirm zeigt, was zuletzt gewählt wurde, egal in welchem Bereich. Passwort geht immer.
{const c0=$("qmode").onchange;$("qmode").onchange=()=>{
  if($("qmode").value==="pw"){if(raum){haupt.zm="pw";me.pz=hell19(un64(me.locked).length);delete me.q;save();done(_T("Entsperren wieder nur mit Passwort."));$("qform").hidden=true;return}
    if(!me.q||me.zm==="pin"){me.zm="pw";save()}}
  return c0()}}
{const s0=$("qform").onsubmit;$("qform").onsubmit=async e=>{
  if(!raum){await s0(e);if(me.q&&me.q.mode==="pin"&&me.zm){delete me.zm;save()}return}
  e.preventDefault();$("error").textContent="";const b=e.submitter||$("qform").querySelector(".main");b.disabled=true;
  try{
    const c=$("q1").value.trim();if(c!==$("qw2").value.trim())throw new Error(_T("Die beiden Eingaben sind nicht gleich."));
    pinGut19(c);const s=await readKey($("qpw").value).catch(()=>{throw new Error(_T("Das Passwort ist falsch."))});
    me.pz=await zu19(s,c);me.q={mode:"pin"};haupt.zm="pin";save();flushSave();$("qform").reset();$("qform").hidden=true;done(_T("PIN gespeichert."));
  }catch(x){fail(x)}
  b.disabled=false}}
function pinGut19(c){if(!/^\d{6,16}$/.test(c))throw new Error(_T("Die PIN braucht 6 bis 16 Ziffern."));if(pinEinfach17(c))throw new Error(_T("Diese PIN ist zu leicht zu erraten."))}
// Neue Passwörter und Codes des Hauptbereichs dürfen nicht das Ablenk-Passwort sein, sonst wäre einer der beiden Bereiche nicht mehr erreichbar.
const VERGEBEN19=()=>new Error(_T("Das ist schon dein Ablenk-Passwort oder deine Ablenk-PIN. Nimm etwas anderes."));
const passt19=async c=>zwDa19()&&!!c&&(!!await auf19(me.zw,c)||!!await auf19(me.zw.pz,c));
for(const [f,ein] of [["pwform","pw1"],["panicform","panic1"],["qform","q1"]]){const s0=$(f).onsubmit;$(f).onsubmit=async e=>{
  e.preventDefault();const b=e.submitter,v=$(ein).value.trim();
  if(v&&zwDa19()){if(b)b.disabled=true;const zu=await passt19(v);if(b)b.disabled=false;if(zu)return fail(VERGEBEN19())}
  return s0(e)}}
// ---------- Einrichten ----------
const h19=t=>neu14("h2","",t),kopf19=(i,t,p)=>{const d=neu14("div","kopf18"),x=neu14("i");x.innerHTML=icon(i);d.append(x,neu14("b","tt14",t),neu14("p","",p));return d};
const liste19=(...l)=>{const d=neu14("div","er18"),o=neu14("ol");l.forEach(([t,s],k)=>{const li=neu14("li"),x=neu14("div");x.append(neu14("b","",t),neu14("small","",s));li.append(neu14("i","",String(k+1)),x);o.append(li)});d.append(o);return d};
const feld19=(id,t,pin)=>{const i=neu14("input","hri16");i.type="password";i.id=id;i.placeholder=t;i.setAttribute("aria-label",t);i.autocomplete="off";i.maxLength=pin?16:36;if(pin)i.inputMode="numeric";return i};
const felder19=(...x)=>{const d=neu14("div","f19");d.append(...x);return d};
function zwSeite19(){
  if(zwDa19())return zwVerwalten19();
  const d=neu14("div","me151");
  d.append(kopf19("eyeoff",_T("Ablenk-Passwort"),_T("Zwingt dich jemand zum Entsperren, gibst du dieses Passwort ein. Es öffnet einen zweiten Bereich statt deiner Chats.")),
    liste19([_T("Zweites Passwort festlegen"),_T("Es muss sich deutlich von deinem ersten unterscheiden.")],[_T("Zweiten Bereich einrichten"),_T("Er hat eine eigene ID, eigene Kontakte und eigene Chats.")],[_T("Ab und zu benutzen"),_T("Ein leerer Bereich fällt auf. Schreibe dort gelegentlich.")]),
    h19(_T("Gut zu wissen")),gruppe14(zeile14("lock",_T("Deine Chats bleiben erhalten"),_T("Dein erstes Passwort öffnet sie wie gewohnt")),zeile14("eyeoff",_T("Kein Hinweis auf deinen Hauptbereich"),_T("Der zweite Bereich zeigt ihn nirgends an")),zeile14("info",_T("Kein Schutz vor Fachleuten"),_T("Eine genaue Untersuchung des Geräts kann Spuren finden"))));
  seite14("",_T("Einrichten"),()=>zwFormular19(false),seiteWeg14,d);$("seite14").setAttribute("aria-label",_T("Ablenk-Passwort"));
}
function zwFormular19(aendern){
  const mitPin=!!(me.q&&me.q.mode==="pin"),d=neu14("div","me151"),bio=!!me.bio&&!aendern;let bioAus=true;
  d.append(neu14("h1","tt14 gross14",aendern?_T("Ablenk-Passwort ändern"):_T("Ablenk-Passwort festlegen")),neu14("p","sub14",_T("Du gibst es auf dem Sperrbildschirm ein, genau wie dein normales Passwort.")),
    h19(_T("Zur Bestätigung")),felder19(feld19("zw0",_T("Dein aktuelles Passwort"))),h19(_T("Neu")),felder19(feld19("zw1",_T("Ablenk-Passwort (8 bis 36 Zeichen)")),feld19("zw2",_T("Ablenk-Passwort wiederholen"))),
    ...(mitPin?[felder19(feld19("zw3",_T("Ablenk-PIN (6 bis 16 Ziffern)"),1),feld19("zw4",_T("Ablenk-PIN wiederholen"),1)),nkA(_T("Du entsperrst mit PIN. Deshalb braucht auch der zweite Bereich eine eigene PIN."))]:[]),
    nkA(_T("Verwechsle die beiden nicht. Das Ablenk-Passwort löscht nichts. Zum Löschen gibt es den Notfall-Code.")),
    ...(bio?[h19(_T("Face ID und Fingerabdruck")),gruppe14(schalt17("face",_T("Damit entsperren"),_T("Besser aus lassen. Sonst öffnet dein Gesicht oder Finger deinen Hauptbereich."),false,c=>{bioAus=!c.checked}))]:[]));
  let laeuft=false;
  seite14("",aendern?_T("Speichern"):_T("Weiter"),async()=>{
    if(laeuft)return;laeuft=true;const go=$("s14go");go.disabled=true;$("error").textContent="";
    try{
      const v=id=>{const x=$(id);return x?x.value:""},pw=v("zw1"),pin=mitPin?v("zw3").trim():"";
      if(pw.length<8||pw.length>36)throw new Error(_T("Das Passwort muss 8 bis 36 Zeichen haben."));
      if(zuEinfach17(pw))throw new Error(_T("Dieses Passwort ist zu leicht zu erraten. Gut sind zum Beispiel vier zufällige Wörter."));
      if(pw!==v("zw2"))throw new Error(_T("Die Passwörter sind nicht gleich."));
      if(mitPin){pinGut19(pin);if(pin!==v("zw4").trim())throw new Error(_T("Die beiden Eingaben sind nicht gleich."))}
      await readKey(v("zw0")).catch(()=>{throw new Error(_T("Dein aktuelles Passwort ist falsch."))});
      if(raum){await sleep(1500);throw new Error(_T("Der zweite Bereich konnte nicht eingerichtet werden. Versuche es später erneut."))}
      if(pw===v("zw0"))throw new Error(_T("Das Ablenk-Passwort muss anders sein als dein Passwort."));
      for(const c of [pw,pin])if(c&&(await panicHit(c)||await hrHit(c)))throw new Error(_T("Das ist schon dein Notfall-Code oder dein Hilfe-Code. Nimm etwas anderes."));
      if(pin&&await readQuick0(pin).then(()=>true,e=>{if(e&&e.offline)throw e;return false}))throw new Error(_T("Das ist schon deine PIN. Nimm eine andere."));
      if(aendern){const s=me.zwS;me.zw={...me.zw,...await zu19(s,pw),...(mitPin?{pz:await zu19(s,pin)}:{})};zwNeu=true;save();flushSave();zwNeu=false;done(_T("Geändert."));zwVerwalten19()}
      else{await zwAnlegen19(pw,pin);if(bio&&bioAus){$("bioset").checked=false;await $("bioset").onchange()}zwUi19();zwFertig19()}
    }catch(e){fail(e)}
    laeuft=false;go.disabled=false;
  },()=>aendern?zwVerwalten19():zwSeite19(),d);
}
async function zwAnlegen19(pw,pin){
  const pair=await crypto.subtle.generateKey(EC,true,["deriveKey"]),pub=b64(await crypto.subtle.exportKey("raw",pair.publicKey)),jwk=await crypto.subtle.exportKey("jwk",pair.privateKey),id=newId();
  await api("register",{p_id:await serverId(id),p_key:pub,p_token:await authToken(jwk)});
  const secret={jwk,pk:b64(rnd(32))},z={id,pub,contacts:{},v20:true,v29:true,v77:true,m18:1,g18:1,k19:1};
  // Gleiches Aussehen und Verhalten wie der Hauptbereich, damit beim Wechsel nichts auffällt.
  for(const k of [...Object.keys(DEFAULTS),"wall","lockAfter","autolock","idleLock","typing","pinShuffle","tour"])if(me[k]!==undefined)z[k]=me[k];
  if(pin)z.q={mode:"pin"};
  const hell={n:b64(rnd(16)),...await zu19(secret,pw),kdf:"a2",pz:pin?await zu19(secret,pin):hell19(un64(me.locked).length)};
  const k=OMC.sha256(new Uint8Array([...enc.encode("onemessage-vault-v1|"),...un64(secret.pk)])),n=rnd(24);
  hell.vault={v:1,n:b64(n),c:b64big(OMC.xchacha20poly1305(k,n,VAAD).encrypt(enc.encode(voll19(JSON.stringify(z)))))};
  await new Promise(r=>{const q=indexedDB.deleteDatabase("onemessage-2");q.onsuccess=q.onerror=q.onblocked=()=>r()});leereDb19();
  me.zw=hell;me.zwA=1;me.zwN=hell.n;me.zwS=secret;me.zwV=hell.vault.n;me.zwT=0;zwNeu=true;save();flushSave();zwNeu=false;
}
function zwFertig19(){
  const d=neu14("div","me151");
  d.append(kopf19("check",_T("Zweiter Bereich ist bereit"),_T("Er hat eine eigene ID. Deine bisherigen Kontakte sehen sie nicht.")),
    h19(_T("Damit er echt wirkt")),gruppe14(zeile14("user",_T("Name und Bild wählen"),_T("Andere als in deinem Hauptbereich")),zeile14("userplus",_T("Zwei oder drei Kontakte hinzufügen"),_T("Personen, die jeder sehen darf")),zeile14("chat",_T("Ab und zu schreiben"),_T("Damit die letzten Nachrichten nicht alt sind"))),
    h19(_T("So wechselst du")),gruppe14(zeile14("lock",_T("App sperren und Passwort eingeben"),_T("Das Passwort entscheidet, welcher Bereich sich öffnet"))),
    nkA(_T("Nachrichten an deinen Hauptbereich kommen erst an, wenn du ihn wieder öffnest.")));
  seite14("",_T("App jetzt sperren"),()=>{seiteWeg14();lock()},()=>seiteWeg14(),d);$("seite14").setAttribute("aria-label",_T("Zweiter Bereich ist bereit"));
}
function zuletzt19(){
  if(!me.zwT)return _T("Noch nie. Öffne ihn und schreibe etwas, damit er echt wirkt.");const t=Math.floor((Date.now()-me.zwT)/864e5);
  return (t<1?_T("Heute"):t===1?_T("Gestern"):_T("Vor ")+t+_T(" Tagen"))+(t>6?_T(". Schreibe wieder etwas, damit er echt wirkt."):"");
}
function zwVerwalten19(){
  const d=neu14("div","me151"),weg=gruppe14(zeile14("trash",_T("Zweiten Bereich löschen"),"",()=>zwLoeschen19()));weg.classList.add("rot19");
  d.append(kopf19("eyeoff",_T("Ablenk-Passwort"),_T("Eingeschaltet")),
    gruppe14(zeile14("key",_T("Passwort ändern"),_T("Für den zweiten Bereich"),()=>zwFormular19(true)),zeile14("chat",_T("Zuletzt benutzt"),zuletzt19())),
    h19(_T("Im Notfall")),gruppe14(zeile14("flamme",_T("Notfall-Code löscht beide Bereiche"),_T("Auch zu viele Fehlversuche")),zeile14("users",_T("Notfall-Kontakte löschen beide Bereiche"),_T("Sobald dein Gerät Internet hat"))),
    nkA(_T("Notfallschutz richtest du nur hier im Hauptbereich ein. Löschst du im zweiten Bereich die ID oder alle Daten, werden ebenfalls beide Bereiche von diesem Gerät gelöscht. Sicherung und Übertragung enthalten nur den Bereich, der gerade offen ist.")),weg,
    nkA(_T("Zum Ändern und Löschen brauchst du dein erstes Passwort.")));
  seite14("",_T("Fertig"),()=>seiteWeg14(),()=>seiteWeg14(),d);$("seite14").setAttribute("aria-label",_T("Ablenk-Passwort"));
}
async function zwLoeschen19(){
  if(!await pwFrage(_T("Zweiten Bereich löschen?"),_T("Seine Chats, Kontakte und Schlüssel werden von diesem Gerät gelöscht. Das lässt sich nicht rückgängig machen.")+" "+PWT17(),_T("Löschen")))return;
  me.zw=zwLeer19();for(const k of ["zwA","zwN","zwS","zwV","zwT"])delete me[k];zwNeu=true;save();flushSave();zwNeu=false;
  const q=indexedDB.deleteDatabase("onemessage-2");q.onsuccess=()=>leereDb19();zwUi19();seiteWeg14();done(_T("Zweiter Bereich gelöscht."));
}
function zwUi19(){const e=$("zw19s");if(e)e.textContent=zwDa19()?_T("An"):_T("Aus")}
$("zw19").onclick=()=>zwSeite19();
{const p0=page;page=function(n){if(n==="notfall"&&me)zwUi19();return p0(n)}}
{const s0=suchListe;suchListe=function(){const r=s0();r.push({t:_T("Ablenk-Passwort"),ort:_T("Notfallschutz"),w:(_T("zweiter Bereich gezwungen entsperren Zwang verstecken")+" "+_T("Ablenk-Passwort")).toLowerCase(),ico:icon("eyeoff"),go:()=>{page("notfall");setTimeout(()=>zwSeite19(),380)}});return r}}
// Das Ziffernfeld wurde beim Start schon gezeichnet und soll die neue Prüfung benutzen.
if(me&&!priv&&!$("pinpad").hidden)pinKeys();
