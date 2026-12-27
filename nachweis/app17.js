// ---------- Version 1.7: Passwort-Abfrage vor dem Abschalten von Schutz ----------
// Wer eine offene App in die Hand bekommt, darf den Schutz nicht abschalten können. Nach fünf falschen Eingaben sperrt sich die App.
let pwRuf17=null,pwNein17=0;
{const z=fensterZu14;fensterZu14=function(){z();const r=pwRuf17;pwRuf17=null;if(r)r(false)}}
function pwFrage(titel,text,knopf,av){
  return new Promise(ja=>{
    const f=neu14("form","pw17"),i=neu14("input","hri16"),go=knopf16(knopf,"nkr16",null);i.type="password";i.id="pwf17";i.placeholder=_T("Dein Passwort");i.autocomplete="current-password";i.maxLength=36;i.setAttribute("aria-label",_T("Dein Passwort"));go.type="submit";go.onclick=null;
    f.append(i,go,knopf16(_T("Abbrechen"),"nkz16",()=>fensterZu14()));
    f.onsubmit=async e=>{e.preventDefault();if(!i.value||go.disabled)return;go.disabled=true;
      const gut=await readKey(i.value).then(()=>true,()=>false);if(pwRuf17!==ja)return;
      if(gut){pwNein17=0;pwRuf17=null;fensterZu14();return ja(true)}
      i.value="";go.disabled=false;if(++pwNein17>=5)return lock();fail(new Error(_T("Das Passwort ist falsch.")));i.focus()};
    fenster14(titel,av||null,nkA(text),f);pwRuf17=ja;setTimeout(()=>{if(pwRuf17===ja)i.focus()},250);
  });
}
const PWT17=()=>_T("Gib zur Bestätigung dein Passwort ein.");
// Sperrzeiten: „Nie“ ist die längste. Verlängern oder Abschalten braucht das Passwort, Verkürzen nicht.
const lang17=v=>{const n=Number(v);return n<0?Infinity:n};
// ---------- Einfache Passwörter und PINs ablehnen ----------
const OFT17=new Set("passwort password passwor pass geheim geheimnis hallo hello qwertz qwerty qwertzu qwertzui qwertzuiop qwertyuiop asdfgh asdfghjkl yxcvbnm zxcvbnm abc abcd abcdef admin administrator root test testtest tester willkommen welcome login letmein iloveyou ichliebedich schatz schatzi liebling mausi baby sommer winter fruehling frühling herbst fussball fußball football baseball basketball master michael daniel alexander andreas thomas stefan jessica nicole melanie dragon monkey sunshine princess prinzessin superman batman pokemon starwars computer internet handy iphone samsung android onemessage onemessagesecret messenger berlin hamburg muenchen münchen deutschland schalke bayern borussia dortmund ficken arschloch killer server changeme default gast guest user benutzer secret".split(" "));
function reihe17(l){for(const z of ["qwertzuiopü","qwertyuiop","asdfghjklöä","yxcvbnm","zxcvbnm","01234567890","abcdefghijklmnopqrstuvwxyz"]){const r=[...z].reverse().join("");if((z+z).includes(l)||(r+r).includes(l))return true}return false}
function zuEinfach17(p){
  const l=String(p).toLowerCase(),kern=l.replace(/^[^a-zäöüß]+|[^a-zäöüß]+$/g,"");
  return new Set(l).size<5||/^(.{1,4})\1+$/.test(l)||reihe17(l)||/^\d+$/.test(l)&&l.length<14||l.length<16&&OFT17.has(kern)||l.length<16&&kern.length>3&&reihe17(kern)||!!me&&!!me.id&&l.replace(/[^a-z0-9]/g,"")===me.id.toLowerCase();
}
const pinEinfach17=p=>new Set(p).size<3||/^(.{1,3})\1+$/.test(p)||reihe17(p);
// ---------- Wartezeit nach Fehlversuchen: unabhängig von der Uhr des Geräts ----------
// Sie läuft nur, solange die App offen ist, und zählt mit einer Uhr, die sich nicht verstellen lässt. Der Rest steht im Speicher.
let warteN=performance.now(),warteS=0;
function warteTick(raus){
  if(me&&!VK&&me.blockedUntil!==undefined){if(me.blockedUntil)me.waitLeft=Math.min(3600000,Math.max(0,me.blockedUntil-Date.now()));delete me.blockedUntil;writeStore(me)} // Wartezeit aus 1.6 übernehmen
  const n=performance.now(),d=Math.max(0,n-warteN);warteN=n;if(!me||!(me.waitLeft>0))return;
  me.waitLeft=Math.max(0,me.waitLeft-d);if(!VK&&(raus||!me.waitLeft||n-warteS>5000)){warteS=n;writeStore(me)}
}
setInterval(()=>warteTick(),1000);addEventListener("pagehide",()=>warteTick(true));
// ---------- Internetverbindung erforderlich ----------
// Mit Notfall-Kontakten öffnet sich die App erst, wenn der Server geantwortet hat, dass niemand gelöscht hat. Gilt für Passwort, PIN,
// Fingerabdruck und Gesicht. Ohne echte Antwort bleibt sie zu. Notfall-Code und Fehlversuche gehen weiter ohne Verbindung.
const netz17=()=>!!(me&&me.nkp&&Array.isArray(me.nkp.l)&&me.nkp.l.length&&me.nkNet!==false);
let netzT=performance.now(),sichtT=performance.now();
{const a=api;api=async function(...x){const r=await a(...x);netzT=performance.now();return r}}
async function nkWahr(p,r){
  const da=new Set();for(const d of r.slice(0,5))if(typeof d==="string"&&hex16.test(d))da.add(await nkSha(d));
  return p.l.filter(x=>da.has(x[1])).length>=(p.n===2?2:1);
}
async function netzTor(){
  if(!netz17())return;const p=me.nkp;let r=null;
  try{r=await Promise.race([api("nk_check",{p_slots:p.l.map(x=>x[0])}),sleep(20000)])}catch{}
  if(!Array.isArray(r))throw Object.assign(new Error(_T("Keine Internetverbindung. Die App bleibt gesperrt, bis der Server erreichbar ist.")),{netz:1});
  if(await nkWahr(p,r)){await panicWipe();throw Object.assign(new Error("…"),{netz:1})}
}
document.addEventListener("visibilitychange",()=>{if(!document.hidden)sichtT=performance.now()});
let offlineP=0;
setInterval(async()=>{
  const n=performance.now();if(!priv||!netz17()||document.hidden||picking||offlineP||n-netzT<300000||n-sichtT<20000)return;
  offlineP=1;try{await api("nk_check",{p_slots:me.nkp.l.map(x=>x[0])})}catch{if(priv&&performance.now()-netzT>=300000)lock()}finally{offlineP=0}
},5000);
// Für die Android-Hülle: fragt nach, während die App im Hintergrund liegt.
window.nkHinten=()=>{if(me)nkWach()};
// ---------- Sperren bei Inaktivität ----------
const IDLE17=[["0",_T("Aus")],["60",_T("Nach 1 Minute")],["120",_T("Nach 2 Minuten")],["300",_T("Nach 5 Minuten")],["600",_T("Nach 10 Minuten")],["900",_T("Nach 15 Minuten")]];
let ruheT=performance.now(),ruheF=false;
const ruheNeu=e=>{if(ruheF&&e&&e.type&&e.type!=="click"&&e.target&&e.target.closest&&e.target.closest("#fen14 button"))return;ruheT=performance.now();if(ruheF){ruheF=false;if(!$("fen14").hidden)fensterZu14()}};
for(const n of ["pointerdown","keydown","input","wheel","touchmove"])addEventListener(n,ruheNeu,{capture:true,passive:true});
const spielt17=()=>!!recNow||picking||typeof vpNow!=="undefined"&&!!vpNow&&!vpNow.paused||[...document.querySelectorAll("audio,video")].some(x=>!x.paused&&!x.ended);
function ruheTick(){
  const s=Number(me&&me.idleLock)||0;if(!priv||!s||document.hidden)return;if(spielt17()){ruheT=performance.now();return}
  const r=s-(performance.now()-ruheT)/1000;if(r<=0)return lock();
  if(r<=10&&!ruheF){ruheF=true;fenster14(_T("Automatische Sperre"),null,nkA(_T("Die App wird in 10 Sekunden gesperrt, weil sie nicht benutzt wird.")),knopf16(_T("Entsperrt lassen"),"nka16",ruheNeu),knopf16(_T("Jetzt sperren"),"nkz16",()=>lock()));$("fen14").setAttribute("role","alertdialog")}
}
setInterval(ruheTick,1000);
const kurz17=v=>v==="0"?_T("Aus"):Number(v)/60+_T(" Min");
function ui17(){
  if(!me)return;$("tm17s").textContent=kurz17(String(me.idleLock||"0"));
  const an=[(me.nk||[]).some(k=>k.st==="ok"),!!setting("newDevWarn"),!!me.panicOn,!!me.hr,me.wipeAt>0].filter(Boolean).length;$("nf17s").textContent=an?an+_T(" von ")+5+_T(" aktiv"):_T("Aus");
  $("panicstate").textContent=me.panicOn?_T("An"):_T("Aus");
}
{const f=fpUi16;fpUi16=function(){f();ui17()};const p=panicUi;panicUi=function(){p();ui17()};const g=page;page=function(n){const r=g(n);if(me)ui17();return r}}
$("tm17").onclick=()=>{
  const alt=String(me.idleLock||"0");
  fenster14(_T("Sperren bei Inaktivität"),null,nkA(_T("Die App sperrt sich automatisch, wenn sie in dieser Zeit nicht benutzt wird.")),gruppe14(...IDLE17.map(([v,t])=>{
    const b=nkWahl(t,"",v===alt,async()=>{
      const n=v==="0"?Infinity:Number(v),a=alt==="0"?Infinity:Number(alt);fensterZu14();
      if(n>a&&!await pwFrage(_T("Sperren bei Inaktivität ändern?"),PWT17(),_T("Ändern")))return;
      me.idleLock=v;ruheT=performance.now();save();flushSave();ui17();done(_T("Sperren bei Inaktivität")+": "+t)});b.querySelector("small").remove();return b})));
};
// ---------- Notfall-Kontakte ----------
const schalt17=(ico,t,s,an,fn)=>{const l=neu14("label","z14"),i=neu14("i"),x=neu14("span","",t),c=neu14("input");i.innerHTML=icon(ico);if(s)x.append(neu14("small","",s));c.type="checkbox";c.setAttribute("role","switch");c.checked=an;c.onchange=()=>fn(c);l.append(i,x,c);return l};
nkSeite=function(){
  const l=me.nk||[],in_=neu14("div","me151"),fest=nkFertig().length;
  const need=n=>async()=>{
    if(n===2&&fest<2){done(_T("Dafür brauchst du zwei Kontakte, die bereit sind."));return nkSeite()}
    if(n===(me.nkNeed===2?2:1))return;
    if(fest&&!await pwFrage(_T("Einstellung ändern?"),PWT17(),_T("Ändern")))return nkSeite();
    try{await nkSync(me.nk||[],n)}catch(e){fail(e)}nkSeite()};
  in_.append(nkA(_T("Geht dein Gerät verloren, können diese Personen deine ID mit einem geheimen Code löschen.")),neu14("h2","",_T("Notfall-Kontakte")),
    gruppe14(...l.map(k=>zeile14("",who(k.id),"",()=>nkKontakt(k),{av:k.id,w:k.st==="ok"?_T("Bereit"):k.st==="yes"?_T("Code zeigen"):_T("Angefragt"),wc:k.st==="yes"?"warn":""})),...(l.length<5?[zeile14("plus",_T("Kontakt hinzufügen"),"",nkNeu)]:[])),
    neu14("h2","",_T("Wer kann deine ID löschen?")),gruppe14(nkWahl(_T("Ein Kontakt genügt"),_T("Im Notfall am schnellsten"),me.nkNeed!==2,need(1)),nkWahl(_T("Zwei Kontakte gemeinsam"),_T("Schutz vor Missbrauch durch eine Person"),me.nkNeed===2,need(2))),
    neu14("h2","",_T("Bei Löschung deiner ID")),gruppe14(
      schalt17("chat",_T("Chat beim Notfall-Kontakt löschen"),"",me.nkChat!==false,c=>{me.nkChat=c.checked;save();for(const k of me.nk||[])nkSend(k.id,{k:"c",s:k.s,c:c.checked?1:0})}),
      schalt17("users",_T("Chats bei allen Kontakten löschen"),_T("Sobald deine Kontakte die App öffnen"),!!me.nkAll,async c=>{
        if(!c.checked&&!await pwFrage(_T("Einstellung ändern?"),PWT17(),_T("Ausschalten")))return nkSeite();
        me.nkAll=c.checked;save();flushSave();nkAllSend().catch(()=>{})})),
    neu14("h2","",_T("Schutz vor Umgehung")),gruppe14(schalt17("lock",_T("Internetverbindung erforderlich"),_T("Ohne Verbindung bleibt die App gesperrt"),me.nkNet!==false,async c=>{
        if(!c.checked&&!await pwFrage(_T("Einstellung ändern?"),PWT17(),_T("Ausschalten")))return nkSeite();
        me.nkNet=c.checked;save();flushSave()})),
    nkA(_T("Gelöscht werden deine ID auf dem Server und alle Daten der App auf deinem Gerät, sobald es mit dem Internet verbunden ist. Das ist endgültig. Bereits gespeicherte Fotos werden nicht gelöscht.")));
  seite14(_T("Notfall-Kontakte"),_T("Fertig"),seiteWeg14,null,in_);
};
nkKontakt=function(k){
  const n=who(k.id),z=[];
  if(k.st==="yes")return nkCode(k).catch(fail);
  if(k.st==="ok")z.push(zeile14("key",_T("Neuen Code erstellen"),_T("Der bisherige Code wird ungültig"),async()=>{fensterZu14();if(await pwFrage(_T("Neuen Code erstellen?"),PWT17(),_T("Erstellen"),k.id))nkCode(k).catch(fail)},{ohne:true}));
  if(k.st==="ask")z.push(zeile14("send2",_T("Erneut anfragen"),_T("Dein Kontakt braucht mindestens Version 1.6"),()=>{fensterZu14();nkSend(k.id,{k:"q",s:k.s,r:k.r,c:me.nkChat!==false?1:0});done(_T("Anfrage gesendet an ")+n+".")},{ohne:true}));
  z.push(zeile14("trash",_T("Entfernen"),_T("Der Code wird sofort ungültig"),async()=>{fensterZu14();
    if(k.st==="ok"&&!await pwFrage(n+_T(" entfernen?"),PWT17(),_T("Entfernen"),k.id))return;
    try{await nkSync((me.nk||[]).filter(y=>y!==k),me.nkNeed);nkSend(k.id,{k:"x",s:k.s})}catch(e){fail(e)}nkSeite()},{rot:true,ohne:true}));
  fenster14(n,k.id,gruppe14(...z));
};
$("nk16").onclick=()=>nkSeite();
// ---------- Chats bei allen Kontakten löschen ----------
// Wer das einschaltet, schickt seinen Kontakten verschlüsselt die Prüfwerte der Notfall-Plätze. Ihre App fragt den Server und löscht
// den Chat nur, wenn der das echte Geheimnis liefert. Eine bloße Behauptung des Servers reicht nicht.
async function nkPaket(){
  const p=me.nkAll&&me.nkp&&me.nkp.l&&me.nkp.l.length?{n:me.nkp.n===2?2:1,l:me.nkp.l}:{n:1,l:[]};
  return {...p,h:hexOf(await crypto.subtle.digest("SHA-256",enc.encode(JSON.stringify([p.n,p.l])))).slice(0,16)};
}
let nkAllL=0;
async function nkAllSend(){
  if(!me||!priv||nkAllL)return;const an=me.nkAll&&netzL17();if(!an&&!Object.keys(me.nkAllTo||{}).length)return;
  nkAllL=1;try{
    const p=await nkPaket(),t=Date.now();
    for(const id of konten17()){
      if(isSup(id)||(me.pending||{})[id]||!trustLoose(id)||kal16(id))continue;const a=(me.nkAllTo||{})[id];if(!a&&!p.l.length)continue;
      if(a&&a.h===p.h&&(a.ok||t-a.t<72000000&&t>=a.t))continue;
      me.nkAllTo={...me.nkAllTo,[id]:{h:p.h,t}};nkSend(id,{k:"g",n:p.n,l:p.l,h:p.h});await sleep(150);
    }save()}finally{nkAllL=0}
}
const netzL17=()=>!!(me.nkp&&me.nkp.l&&me.nkp.l.length);
{const s=nkSync;nkSync=async function(...a){const r=await s(...a);nkAllSend().catch(()=>{});return r}}
{const n0=nkIn;nkIn=async function(f,x){
  if(x.k==="g"){
    if(!me.contacts[f]||(me.blocked||{})[f]||(me.pending||{})[f]||!trustLoose(f)||!Array.isArray(x.l)||x.l.length>5||!/^[0-9a-f]{16}$/.test(x.h||"")||!x.l.every(y=>Array.isArray(y)&&y.length===2&&hex16.test(y[0])&&hex16.test(y[1])))return false;
    me.nkWatch={...me.nkWatch};if(x.l.length)me.nkWatch[f]={n:x.n===2?2:1,l:x.l.map(y=>[y[0],y[1]])};else delete me.nkWatch[f];save();nkSend(f,{k:"b",h:x.h});return false;
  }
  if(x.k==="b"){const a=(me.nkAllTo||{})[f];if(a&&a.h===x.h){me.nkAllTo={...me.nkAllTo,[f]:{...a,ok:1}};save()}return false}
  return n0(f,x)}}
let schauL=0;
async function nkSchau(){
  if(!me||!priv||schauL)return;schauL=1;
  try{for(const [id,p] of Object.entries(me.nkWatch||{})){
    const r=await api("nk_check",{p_slots:p.l.map(x=>x[0])}).catch(()=>null);if(!priv)return;
    if(!Array.isArray(r)||!await nkWahr(p,r))continue;
    const n=who(id),still=weg17(id);me.nkWatch={...me.nkWatch};delete me.nkWatch[id];await nkAufraeumen(id,true);if(!still)done(n+_T(" hat die ID gelöscht. Der Chat wurde entfernt."));
  }}finally{schauL=0}
}
setInterval(()=>{if(priv&&!document.hidden){nkSchau().catch(()=>{});nkAllSend().catch(()=>{})}},1800000);
{const e0=enter;enter=async function(...a){const r=await e0.apply(this,a);ruheT=netzT=sichtT=performance.now();ui17();setTimeout(()=>{if(priv){nkSchau().catch(()=>{});nkAllSend().catch(()=>{})}},5000);return r}}
// ---------- Fehlversuche und Hilferuf ----------
fpSeite=function(){
  const in_=neu14("div","me151"),jetzt=me.wipeAt||0,w=(n,t,s)=>nkWahl(t,s,jetzt===n,async()=>{
    if(jetzt&&(!n||n>jetzt)&&!await pwFrage(_T("Einstellung ändern?"),PWT17(),_T("Ändern")))return fpSeite();
    me.wipeAt=n;me.fpn=0;save();flushSave();fpUi16();fpSeite()});
  in_.append(nkA(_T("Nach zu vielen falschen Passwörtern oder PINs löscht die App alle Daten auf diesem Gerät. Das funktioniert auch ohne Internet.")),neu14("h2","",_T("Alle Daten löschen nach")),
    gruppe14(w(0,_T("Nie"),_T("Die Wartezeit wird mit jedem Versuch länger")),w(10,_T("10 Fehlversuchen"),_T("Empfohlen")),w(20,_T("20 Fehlversuchen"),_T("Wenn auch Kinder dein Gerät benutzen"))),
    nkA(_T("Rechnungen im getarnten Taschenrechner zählen nicht. Deine ID bleibt auf dem Server. Mit einer ID-Sicherung kannst du sie weiter nutzen, die Chats sind gelöscht.")),
    gruppe14(zeile14("key",_T("ID sichern"),me.bk?_T("Du hast eine Sicherung"):_T("Du hast noch keine Sicherung"),()=>{seiteWeg14();page("sichern")})));
  seite14(_T("Fehlversuche"),_T("Fertig"),seiteWeg14,null,in_);
};
$("fp16").onclick=()=>fpSeite();
