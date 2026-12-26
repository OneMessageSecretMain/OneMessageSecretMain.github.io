// ---------- Version 1.6: Darstellung als ruhige Zeilen ----------
// Statt Kacheln und Feldern steht rechts der Wert, die Auswahl kommt als Fenster von unten. Die Vorschau oben bleibt sichtbar.
// Das echte <select> bleibt versteckt und steuert weiter alles.
const F16={green:"#30d158",blue:"#3b9eff",violet:"#a78bfa",orange:"#ff9f0a"};
{for(const k of ["theme","accent","face","font","wall","bubble"]){
  const sel=document.querySelector('[data-page="look"] [data-sel="'+k+'"]'),row=sel.closest(".row"),alt=row.querySelector(".seg13"),name=pickTitle(sel);
  if(alt)alt.remove();row.classList.remove("wahl13");row.classList.add("dz16");
  if(k==="accent"){const p=neu14("i","dp16 dw16"),zeig=()=>p.style.setProperty("--f",F16[sel.value]);[...row.children].find(x=>x.tagName==="SPAN").after(p);zeig();const sp=syncPicks;syncPicks=function(){sp();zeig()}}
  row.addEventListener("click",e=>{e.preventDefault();e.stopPropagation();wahl16(k,sel,name)},true);
 }}
function wahl16(k,sel,name){
  scrollTo(0,0);
  const g=gruppe14(...[...sel.options].map((o,i)=>{
    const b=neu14("button","z14 gr151 dw_"+k+(k==="face"?" f15":"")),x=neu14("span","",o.textContent);b.type="button";b.dataset.v=o.value;b.setAttribute("aria-pressed",String(o.value===sel.value));
    if(k==="font")x.style.setProperty("font-size",[.9,1,1.15,1.3][i]+"em","important");
    if(k==="accent"){const p=neu14("i","dp16");p.style.setProperty("--f",F16[o.value]);b.append(p)}
    b.append(x);b.insertAdjacentHTML("beforeend",icon("check"));
    b.onclick=()=>{if(k==="wall"&&o.value==="photo")fensterZu14();sel.value=o.value;sel.dispatchEvent(new Event("change",{bubbles:true}));for(const y of g.children)y.setAttribute("aria-pressed",String(y===b))};return b}));
  fenster14(name,null,g);$("fen14").classList.add("klar16");
}
// ---------- Nachrichten verdecken ----------
// Texte sind unscharf, bis man sie gedrückt hält. Kurzes Antippen öffnet das Menü, nie das verdeckte Foto oder den Link.
{const lk=look;look=function(){lk();document.body.classList.toggle("vd16",!!setting("hideMsgs"))};
 const m=$("msgs");let el=null,t=0,lang=false;
 const zu=()=>{clearTimeout(t);if(el){el.classList.remove("auf16");el=null}};
 m.addEventListener("pointerdown",e=>{zu();lang=false;if(!setting("hideMsgs")||e.button>0)return;const x=e.target.closest(".msg");if(!x)return;t=setTimeout(()=>{el=x;lang=true;x.classList.add("auf16")},140)},{passive:true});
 for(const n of ["pointerup","pointercancel"])addEventListener(n,zu,{passive:true});addEventListener("blur",zu);
 addEventListener("click",e=>{if(!me||!setting("hideMsgs")||!m.contains(e.target))return;const x=e.target.closest(".msg"),h=lang;lang=false;if(!x)return;
  if(h){e.preventDefault();e.stopImmediatePropagation();return}
  if(e.target.closest("img,a,.dat15 button")){e.preventDefault();e.stopImmediatePropagation();msgTap({target:x})}},true);}
// ---------- Falsche Passwörter ----------
// Nur echte falsche Eingaben zählen (Passwort oder PIN), keine Netz- oder Speicherfehler. Läuft ohne Internet.
function zuViel16(){me.fpn=(me.fpn||0)+1;return me.wipeAt>0&&me.fpn>=me.wipeAt}
function rest16(){const n=me&&me.wipeAt>0?me.wipeAt-(me.fpn||0):9;return n===3?" "+_T("Noch 3 Versuche, dann leert sich die App."):n===2?" "+_T("Noch 2 Versuche, dann leert sich die App."):n===1?" "+_T("Noch ein Versuch, dann leert sich die App."):""}
const nkA=(...x)=>neu14("p","still14 nkp16",x.join(""));
const nkWahl=(t,sub,an,fn)=>{const b=neu14("button","z14 gr151"),x=neu14("span","",t);b.type="button";b.setAttribute("aria-pressed",String(an));x.append(neu14("small","",sub));b.append(x);b.insertAdjacentHTML("beforeend",icon("check"));b.onclick=()=>{for(const y of b.parentNode.children)y.setAttribute("aria-pressed",String(y===b));fn()};return b};
function fpUi16(){$("fp16s").textContent=me&&me.wipeAt>0?_T("Nach ")+me.wipeAt+_T(" Versuchen"):_T("Aus")}
function fpSeite(){
  const in_=neu14("div","me151"),w=(n,t,s)=>nkWahl(t,s,(me.wipeAt||0)===n,()=>{me.wipeAt=n;me.fpn=0;save();flushSave();fpUi16()});
  in_.append(nkA(_T("Gibt jemand zu oft ein falsches Passwort oder eine falsche PIN ein, leert sich die App auf diesem Handy. Das klappt auch ohne Internet.")),neu14("h2","",_T("Alles löschen nach")),
    gruppe14(w(0,_T("Nie"),_T("Nur immer länger warten, so wie bisher")),w(10,_T("10 falschen Versuchen"),_T("Empfohlen")),w(20,_T("20 falschen Versuchen"),_T("Wenn Kinder oft an deinem Handy sind"))),
    nkA(_T("Rechnungen im getarnten Taschenrechner zählen nicht. Deine ID bleibt auf dem Server. Mit einer ID-Sicherung kannst du damit weitermachen, die Chats sind weg.")),
    gruppe14(zeile14("key",_T("ID sichern"),me.bk?_T("Du hast eine Sicherung"):_T("Du hast noch keine Sicherung"),()=>{seiteWeg14();page("sichern")})));
  seite14(_T("Falsche Passwörter"),_T("Fertig"),seiteWeg14,null,in_);
}
$("fp16").onclick=fpSeite;
{const l=list;list=function(...a){const r=l.apply(this,a);fpUi16();return r}}
// ---------- Rundgang nach dem Anlegen der ID ----------
const RG16=[
 {t:_T("Zwei Server, keiner weiß alles"),p:_T("Beide sehen deine Nachrichten nur verschlüsselt, als Zeichensalat."),f:()=>{
   const w=neu14("div","weg16"),st=(ic,b,x,z)=>{const d=neu14("div","st16"+(z?"":" an16")),i=neu14("i"),n=neu14("div");i.innerHTML=icon(ic);n.append(neu14("b","",b),...x.map(y=>neu14("small","",y)));if(z){const q=neu14("em","zs16");q.innerHTML=icon("lock");q.append(neu14("span","",_T("Nachricht nur verschlüsselt")));n.append(q)}d.append(i,n);return d};
   w.append(st("lock",_T("Dein Handy"),[_T("Verschlüsselt die Nachricht")]),st("eyeoff",_T("Der Vermittler"),[_T("Sieht: IP-Adresse, Uhrzeit, ungefähre Größe, ob du sendest oder abholst"),_T("Sieht nicht: ID, Empfänger")],1),
     st("eyeoff",_T("Der Server"),[_T("Sieht: Briefkasten, Uhrzeit, ungefähre Größe"),_T("Sieht nicht: IP-Adresse, Absender")],1),st("chat",_T("Das Handy deines Freundes"),[_T("Nur hier wird sie wieder lesbar")]));
   return [w,nkA(_T("Beide Server betreiben zurzeit wir selbst."))]}},
 {t:_T("Das macht One Message Secret besonders"),p:_T("Alles schon dabei. Das meiste schaltest du in den Einstellungen ein."),f:()=>[gruppe14(
   zeile14("lock",_T("Tarnung als Taschenrechner"),_T("Eine geheime Rechnung öffnet die App")),zeile14("chat",_T("Tarn-Nachrichten"),_T("Verstecken, wann du wirklich schreibst")),
   zeile14("mic",_T("Verstellte Stimme"),_T("Deine Sprachnachrichten klingen tiefer")),zeile14("eyeoff",_T("Verdeckte Nachrichten"),_T("Unscharf, bis du sie gedrückt hältst")),
   zeile14("users",_T("Notfall-Kontakte"),_T("Handy weg? Sie löschen deine ID")),zeile14("bell",_T("Stiller Hilferuf"),_T("Schickt unbemerkt eine Nachricht")),zeile14("shield",_T("Zum Nachprüfen"),_T("Der Quelltext der Web-App ist öffentlich")))]},
 {t:_T("Prüft euch einmal"),p:_T("So weißt du, dass wirklich dein Freund schreibt und niemand dazwischen sitzt."),f:()=>{
   const pk=(c,n,b,x)=>{const d=neu14("div","z14 pk16"),i=neu14("i","p16 "+c),y=neu14("span","",b);for(let k=0;k<3;k++)i.append(neu14("u",k<n?"an":""));y.append(neu14("small","",x));d.append(i,y);return d};
   return [gruppe14(pk("r",1,_T("Neu"),_T("Ihr habt euch noch nicht geprüft")),pk("o",2,_T("Im Chat bestätigt"),_T("Ihr kennt euch nur von hier")),pk("g",3,_T("Geprüft"),_T("Ihr habt euch gegenseitig gescannt"))),
    neu14("h2","",_T("So geht’s")),gruppe14(zeile14("qr",_T("Trefft euch und scannt euch"),_T("Einer zeigt den QR-Code, der andere scannt. Dann tauscht ihr.")))]}},
 {t:_T("Wenn mal was passiert"),p:_T("Am Anfang ist alles aus. Du findest es unter Einstellungen, Sicherheit."),f:()=>[gruppe14(
   zeile14("users",_T("Notfall-Kontakte"),_T("Dein Handy ist weg? Ein Freund löscht deine ID mit einem Code.")),zeile14("trash",_T("Notfall-Code"),_T("Löscht sofort alles auf diesem Handy")),
   zeile14("bell",_T("Stiller Hilferuf"),_T("Schickt unbemerkt eine Nachricht an deine Kontakte")),zeile14("lock",_T("Falsche Passwörter"),_T("Nach zu vielen Versuchen leert sich die App"))),
   nkA(_T("Der Hilferuf ersetzt keinen Notruf. Bei Lebensgefahr ruf die 110 oder 112."))]},
 {t:_T("Noch kurz einrichten"),p:_T("Dann bist du startklar."),f:()=>{const zu=f=>()=>{rgEnde16();f()};return [gruppe14(
   zeile14("key",_T("ID sichern"),_T("Sonst ist sie weg, wenn dein Handy kaputtgeht"),zu(()=>{home();tab("settings");page("sichern")})),
   zeile14("bell",_T("Benachrichtigungen"),_T("Ohne Namen und ohne Text"),zu(()=>{home();tab("settings");page("notify")})),zeile14("plus",_T("Freund hinzufügen"),_T("Mit QR-Code oder ID"),zu(()=>{home();tab("chats");openAdd("contact")}))),
   neu14("h2","",_T("Gut zu wissen")),gruppe14(zeile14("lock",_T("Passwort vergessen?"),_T("Niemand kann es zurücksetzen, auch wir nicht")),zeile14("info",_T("Die App ist neu"),_T("Noch hat sie keine Fachfirma geprüft")))]}}];
function rundgang16(n){
  const g=RG16[n],letzte=n===RG16.length-1,in_=neu14("div","me151 rg16"),bar=neu14("div","bar16");bar.setAttribute("aria-label",_T("Seite ")+(n+1)+_T(" von ")+RG16.length);bar.setAttribute("role","img");
  for(let k=0;k<RG16.length;k++)bar.append(neu14("i",k<=n?"an":""));
  in_.append(bar,neu14("h1","tt14 gross14",g.t),neu14("p","sub14",g.p),...g.f());
  seite14("",letzte?_T("Zu den Chats"):_T("Weiter"),()=>letzte?(rgEnde16(),home(),tab("chats")):rundgang16(n+1),n?()=>rundgang16(n-1):rgEnde16,in_);$("seite14").setAttribute("aria-label",g.t);
  let u=$("rgx16");if(!u){u=neu14("button","",_T("Überspringen"));u.type="button";u.id="rgx16";u.onclick=rgEnde16;$("seite14").firstElementChild.append(u)}
  u.hidden=letzte;$("s14back").style.visibility=n?"":"hidden";
}
function rgEnde16(){const u=$("rgx16");if(u)u.remove();$("s14back").style.visibility="";seiteWeg14()}
{const w=$("wgo").onclick;$("wgo").onclick=()=>{w();rundgang16(0)};
 const r=zeile14("sparkle",_T("Rundgang"),_T("Alles Wichtige auf fünf Seiten"),()=>rundgang16(0)),g=gruppe14(r);g.id="rg16g";$("disclist").before(g);}
// ---------- Notfall-Kontakte (Version 1.6, braucht Server 1.3) ----------
// Der Code besteht aus drei Wörtern. Erst zusammen mit einem Zufallswert in der App des Kontakts (r) entsteht daraus das
// Geheimnis d. Der Server kennt nur SHA-256(d) und lässt fünf Versuche zu. Nach dem Löschen gibt er d an das Handy weiter,
// und das prüft es selbst nach: Der Server allein kann kein Handy leeren.
const W16={de:"abend acker adler affe allee ampel anker apfel arbeit arena asche astronaut atlas auge august ausflug auto axt bagger bahn balkon ball banane bank baum becher berg besen bett biene birne blatt blau blitz blume boden bohne boot brief brille brot brunnen buch bucht burg bus butter dach dackel dampf decke delfin diamant donner dorf drache draht dschungel duft ecke eiche eimer eis elefant ente erbse erde esel eule fabrik faden fahne falke farbe feder feld fels fenster ferien feuer film finger fisch flasche floh fluss forelle foto frosch fuchs funke gabel gans garten gebirge geige geist gitarre glas glocke gold gras gurke hafen hafer hahn hammer hand hase haus hecht hecke hemd herbst herz himmel hirsch hof honig hose hotel hund hut igel insel jacke januar juli kaffee kaktus kamel kamin kanal karte kater kegel keks keller kerze kino kirsche kissen klavier klee koffer kohle komet kompass konzert korb kran kreide krone kuchen kugel kunst kupfer lachs lampe laterne laub leiter lied linde linse licht mais mantel markt mauer maus meer melone messe metall milch mond moos motor muschel nadel nagel nebel nest netz nuss ofen onkel orange orgel palme papier park pfau pfeffer pferd pilz pinsel pirat planet post pudel puppe quelle rabe rad rakete regen reis ring ritter robbe rose rot rucksack saft salz sand schaf schiff schnee schuh see segel seil silber sofa sommer sonne spiegel spinne stein stern stiefel storch strand strom stuhl sturm tafel tal tanne tasse taube teich teller tiger tisch tomate topf tor traube treppe tulpe turm uhr",en:"acorn almond amber anchor apple apron arrow autumn bacon badge bagel balcony ball bamboo banana banner barn basket beach bean bear bell bench berry bike bird biscuit blanket blossom boat bone book boot bottle bowl branch bread brick bridge broom brush bucket butter button cabin cactus camel candle canoe canyon carpet carrot castle cat cave chair chalk cheese cherry chess circus cliff clock cloud clover coat cobra coconut coffee comet compass cookie copper coral corn cotton cow crab crane crayon creek cricket crown cup curtain daisy deer desert diamond dolphin donkey door dragon drum duck eagle earth echo elbow engine falcon farm feather fence fern ferry field fig finch fire fish flag flute fog forest fork fountain fox frog garden garlic ginger giraffe glacier glove goat gold goose grape grass guitar hammer harbor harp hat hawk hazel hedge helmet hill honey horse hotel house island ivory jacket jam jelly jungle kettle key kite kiwi ladder lake lamp lantern leaf lemon lily lion lizard lobster lotus magnet mango maple marble market meadow melon metal milk mirror mitten moon moose moss motor mountain mouse museum napkin needle nest noodle nutmeg oak ocean olive onion orbit orchid otter owl oyster paddle palm panda paper parrot peach pear pearl pebble pencil pepper piano pickle pigeon pillow pilot pine pirate planet plum pocket pond pony potato pumpkin puzzle quilt rabbit raccoon radio rain raven ribbon rice river robin rocket rope rose saddle salmon salt sand scarf seal shell ship silver sled snow soap sofa spider spoon squirrel star stone storm sugar"};
const NK16="nk",hex16=/^[0-9a-f]{64}$/,b32_16=x=>{try{return typeof x==="string"&&x.length<60&&un64(x).length===32}catch{return false}};
const gut16=id=>!!me.contacts[id]&&!(me.blocked||{})[id]&&!(me.pending||{})[id]&&!isSup(id)&&!!(me.verified||{})[id]&&(me.vby||{})[id]===me.verified[id];
const nkSend=(id,o)=>sendCtl(id,REACT+JSON.stringify({id:randomId(),e:NK16,...o}));
const nkSha=async d=>hexOf(await crypto.subtle.digest("SHA-256",unhex(d)));
const nkD=async(w,r)=>hexOf(await OMC.argon2id({password:"onemessage-helfer|"+w.join(" "),salt:un64(r),parallelism:1,iterations:3,memorySize:65536,hashLength:32,outputType:"binary"}));
const worte16=t=>String(t||"").toLowerCase().replace(/[^a-zäöüß]+/g," ").trim().split(" ").filter(Boolean);
const nkWort=new Set((W16.de+" "+W16.en).split(" "));
const knopf16=(t,cls,fn)=>{const b=neu14("button","kn14 "+cls,t);b.type="button";b.onclick=fn;return b};
const nkFertig=()=>(me.nk||[]).filter(k=>k.st==="ok");
async function nkSync(list,need){
  const l=list.filter(k=>k.st==="ok");need=l.length>1?need||1:1;
  await api("nk_set",{...auth(),p_slots:l.map(k=>({s:k.s,v:k.v})),p_need:need});
  me.nk=list;me.nkNeed=need;me.nkp={n:need,l:l.map(k=>[k.s,k.v])};save();flushSave();fpUi16();
}
// Fragt vor dem Entsperren und wenn die Anmeldung scheitert, ob ein Notfall-Kontakt gelöscht hat.
async function nkWach(){
  const p=me&&me.nkp;if(!p||!Array.isArray(p.l)||!p.l.length)return false;
  let r=null;try{r=await api("nk_check",{p_slots:p.l.map(x=>x[0])})}catch{return false}
  if(!Array.isArray(r))return false;
  const da=new Set();for(const d of r.slice(0,5))if(typeof d==="string"&&hex16.test(d))da.add(await nkSha(d));
  if(!me||p.l.filter(x=>da.has(x[1])).length<(p.n===2?2:1))return false;
  await panicWipe();return true;
}
const nkZu=()=>{if(me&&!priv)nkWach()}; // offen erledigt das goneCheck, sobald die Anmeldung scheitert
setTimeout(nkZu,300);setInterval(()=>{if(!document.hidden)nkZu()},60000);window.addEventListener("online",nkZu);
document.addEventListener("visibilitychange",()=>{if(!document.hidden)nkZu()});
const seiteOffen16=t=>!$("seite14").hidden&&$("s14t").textContent===t;
async function nkIn(f,x){
  const p=x.k,jetzt=()=>{if(seiteOffen16(_T("Notfall-Kontakte")))nkSeite();if(seiteOffen16(_T("Stiller Hilferuf")))hrSeite()};
  if(p==="q"){
    if(!gut16(f)||!hex16.test(x.s||"")||!b32_16(x.r))return false;
    if((me.nkFor||{})[f]&&me.nkFor[f].s===x.s){nkSend(f,{k:"a",s:x.s});return false}
    me.nkAsk={...me.nkAsk,[f]:{s:x.s,r:x.r,c:x.c?1:0}};
    if(open&&open.id===f&&!document.hidden){save();nkAnfrage(f)}else{me.unread={...me.unread,[f]:((me.unread||{})[f]||0)+1};previews[f]=_T("Möchte dich als Notfall-Kontakt");markChat(f);save();if(!open)list()}
    return true;
  }
  if(p==="a"){const k=(me.nk||[]).find(k=>k.id===f&&k.s===x.s);if(k&&k.st==="ask"){k.st="yes";save();done(who(f)+_T(" hat zugesagt. Zeig jetzt den Code unter Notfall-Kontakte."));jetzt()}return false}
  if(p==="c"){const n=(me.nkFor||{})[f];if(n&&n.s===x.s){me.nkFor={...me.nkFor,[f]:{...n,c:x.c?1:0}};save()}return false}
  if(p==="x"){
    const n=(me.nkFor||{})[f],a=(me.nkAsk||{})[f];
    if(n&&n.s===x.s){me.nkFor={...me.nkFor};delete me.nkFor[f];save();done(_T("Du bist kein Notfall-Kontakt mehr von ")+who(f)+".")}
    if(a&&a.s===x.s){me.nkAsk={...me.nkAsk};delete me.nkAsk[f];save()}
    const k=(me.nk||[]).find(k=>k.id===f&&k.s===x.s);
    if(k){done(who(f)+_T(" ist nicht mehr dein Notfall-Kontakt."));await nkSync(me.nk.filter(y=>y!==k),me.nkNeed).catch(()=>{k.st="weg";save()});jetzt()}
    return false;
  }
  if(p==="h"){if(gut16(f)&&b32_16(x.r)){me.hrFrom={...me.hrFrom,[f]:x.r};save();nkSend(f,{k:"j"})}return false}
  if(p==="j"){const h=(me.hr||{}).l&&me.hr.l[f];if(h&&!h.ok){h.ok=1;save();jetzt()}return false}
  if(p==="i"){if((me.hrFrom||{})[f]){me.hrFrom={...me.hrFrom};delete me.hrFrom[f];save()}return false}
  return false;
}
function nkAnfrage(id){
  const a=(me.nkAsk||{})[id];if(!a)return;const n=who(id),weg=()=>{me.nkAsk={...me.nkAsk};delete me.nkAsk[id];save();fensterZu14()};
  fenster14(n+_T(" möchte dich als Notfall-Kontakt"),id,gruppe14(zeile14("key",_T("Du bekommst einen geheimen Code"),n+_T(" sagt ihn dir persönlich")),zeile14("trash",_T("Damit kannst du die ID löschen"),_T("Nur, wenn das Handy weg ist oder du darum gebeten wirst")),zeile14("lock",_T("Behalte ihn für dich"),_T("Das Löschen ist endgültig"))),
    knopf16(_T("Annehmen"),"nka16",()=>{me.nkFor={...me.nkFor,[id]:a};weg();nkSend(id,{k:"a",s:a.s});done(_T("Du bist jetzt Notfall-Kontakt von ")+n+".")}),knopf16(_T("Ablehnen"),"nkz16",()=>{weg();nkSend(id,{k:"x",s:a.s})}));
}
function nkSeite(){
  const l=me.nk||[],in_=neu14("div","me151"),sch=neu14("label","z14"),i=neu14("i"),x=neu14("span","",_T("Chat auch bei ihnen löschen")),sw=neu14("input"),fest=nkFertig().length;
  i.innerHTML=icon("chat");x.append(neu14("small","",_T("Dein Chat verschwindet dann auch auf ihrem Handy")));sw.type="checkbox";sw.setAttribute("role","switch");sw.checked=me.nkChat!==false;
  sw.onchange=()=>{me.nkChat=sw.checked;save();for(const k of me.nk||[])nkSend(k.id,{k:"c",s:k.s,c:sw.checked?1:0})};sch.append(i,x,sw);
  const need=n=>async()=>{if(n===2&&fest<2){done(_T("Dafür brauchst du zwei Kontakte, die bereit sind."));return nkSeite()}try{await nkSync(me.nk||[],n)}catch(e){fail(e)}nkSeite()};
  in_.append(nkA(_T("Ist dein Handy weg, können diese Personen dich mit einem geheimen Code löschen.")),neu14("h2","",_T("Notfall-Kontakte")),
    gruppe14(...l.map(k=>zeile14("",who(k.id),"",()=>nkKontakt(k),{av:k.id,w:k.st==="ok"?_T("Bereit"):k.st==="yes"?_T("Code zeigen"):_T("Angefragt"),wc:k.st==="yes"?"warn":""})),...(l.length<5?[zeile14("plus",_T("Kontakt hinzufügen"),"",nkNeu)]:[])),
    neu14("h2","",_T("Wer kann dich löschen?")),gruppe14(nkWahl(_T("Einer reicht"),_T("Geht im Notfall am schnellsten"),me.nkNeed!==2,need(1)),nkWahl(_T("Zwei zusammen"),_T("Schützt dich, wenn einer den Code missbraucht"),me.nkNeed===2,need(2))),
    neu14("h2","",_T("Zusätzlich")),gruppe14(sch),
    nkA(_T("Gelöscht werden deine ID auf dem Server und alles in der App auf deinem Handy, sobald sie dort startet und Internet hat. Das ist endgültig, auch eine ID-Sicherung hilft dann nicht mehr.")));
  seite14(_T("Notfall-Kontakte"),_T("Fertig"),seiteWeg14,null,in_);
}
function wahlKontakt16(titel,nicht,fn){
  const l=Object.keys(me.contacts).filter(id=>gut16(id)&&!nicht.includes(id)).sort((a,b)=>who(a).localeCompare(who(b)));
  fenster14(titel,null,l.length?gruppe14(...l.map(id=>zeile14("",who(id),"",()=>{fensterZu14();fn(id)},{av:id}))):nkA(_T("Das geht nur mit Kontakten, die ihr beim Treffen gegenseitig geprüft habt. Gerade gibt es keinen weiteren.")));
}
function nkNeu(){wahlKontakt16(_T("Wer soll dein Notfall-Kontakt sein?"),(me.nk||[]).map(k=>k.id),id=>{
  const k={id,s:hexOf(rnd(32)),r:b64(rnd(32)),st:"ask"};me.nk=[...(me.nk||[]),k];save();nkSend(id,{k:"q",s:k.s,r:k.r,c:me.nkChat!==false?1:0});nkSeite();done(_T("Anfrage verschickt an ")+who(id)+".")})}
function nkKontakt(k){
  const n=who(k.id),z=[];
  if(k.st==="yes")return nkCode(k).catch(fail);
  if(k.st==="ok")z.push(zeile14("key",_T("Neuen Code machen"),_T("Der alte gilt dann nicht mehr"),()=>{fensterZu14();nkCode(k).catch(fail)},{ohne:true}));
  if(k.st==="ask")z.push(zeile14("send2",_T("Noch mal fragen"),_T("Dein Kontakt braucht mindestens Version 1.6"),()=>{fensterZu14();nkSend(k.id,{k:"q",s:k.s,r:k.r,c:me.nkChat!==false?1:0});done(_T("Anfrage verschickt an ")+n+".")},{ohne:true}));
  z.push(zeile14("trash",_T("Entfernen"),_T("Der Code gilt dann sofort nicht mehr"),async()=>{fensterZu14();try{await nkSync((me.nk||[]).filter(y=>y!==k),me.nkNeed);nkSend(k.id,{k:"x",s:k.s})}catch(e){fail(e)}nkSeite()},{rot:true,ohne:true}));
  fenster14(n,k.id,gruppe14(...z));
}
async function nkCode(k){
  const L=(LANG==="de"?W16.de:W16.en).split(" "),w=[...rnd(3)].map(b=>L[b]),n=who(k.id),v=await nkSha(await nkD(w,k.r)),neu={...k,v,st:"ok"};
  await nkSync((me.nk||[]).map(y=>y===k?neu:y),me.nkNeed);
  const in_=neu14("div","me151"),kopf=neu14("div","mk151"),av=neu14("span","avatar"),t=neu14("div"),c=neu14("div","nkc16");paint(av,k.id);t.append(neu14("b","tt14",n),neu14("small","",_T("Dein Notfall-Kontakt")));kopf.append(av,t);for(const y of w)c.append(neu14("b","",y));
  in_.append(kopf,neu14("h2","",_T("Der geheime Code")),c,nkA(_T("Sag ihn persönlich, am besten beim Treffen. Nicht im Chat und nicht per SMS.")),
    gruppe14(zeile14("lock",_T("Nur für ")+n,_T("Jeder Kontakt bekommt einen eigenen Code")),zeile14("eye",_T("Wird nur jetzt gezeigt"),_T("Vergessen? Dann machst du einen neuen"))));
  seite14(_T("Code weitergeben"),n+_T(" kennt den Code"),nkSeite,nkSeite,in_);
}
// Beim Notfall-Kontakt: Drei Wörter aus der Liste gehen nie als Nachricht raus, ohne vorher zu fragen.
function nkErkannt(c,text){
  if(!c||c.gid||c.edit||!(me.nkFor||{})[c.id])return false;
  const w=worte16(text);if(w.length!==3||w.filter(x=>nkWort.has(x)).length<2)return false;
  nkFrage(c.id,w,text);return true;
}
function nkFrage(id,w,text){
  const n=who(id),geht=async b=>{b.disabled=true;b.textContent=_T("Einen Moment …");try{await nkFeuer(id,w)}catch(e){fensterZu14();fail(e)}};
  fenster14(n+_T(" löschen?"),id,nkA(_T("Das sieht aus wie der Notfall-Code. Er wurde nicht als Nachricht verschickt.")),
    gruppe14(zeile14("trash",_T("Die ID wird sofort gelöscht"),_T("Niemand kann mehr an sie schreiben")),zeile14("lock",_T("Die App auf dem Handy wird geleert"),_T("Beim nächsten Start mit Internet")),...((me.nkFor[id]||{}).c?[zeile14("chat",_T("Euer Chat verschwindet"),_T("Auch hier auf deinem Handy"))]:[])),
    knopf16(n+_T(" endgültig löschen"),"nkr16",e=>geht(e.currentTarget)),...(text?[knopf16(_T("Als Nachricht senden"),"nkz16",()=>{fensterZu14();const c=open;if(c&&c.id===id){$("text").value="";draft(id,"");post(c,text).then(()=>markChat(id)).catch(fail)}})]:[]),knopf16(_T("Abbrechen"),"nkz16",fensterZu14));
}
async function nkFeuer(id,w){
  const f=me.nkFor[id];if(!f)return;const n=who(id),a=String(await api("nk_fire",{p_slot:f.s,p_d:await nkD(w,f.r)})),m=/^falsch:(\d)$/.exec(a);
  fensterZu14();
  if(open&&open.id===id){$("text").value="";draft(id,"")}
  if(a==="weg"){await nkAufraeumen(id,!!f.c);fenster14(n+_T(" ist gelöscht"),null,gruppe14(zeile14("check",_T("Die ID gibt es nicht mehr"),_T("Sie kann auch nicht neu angelegt werden")),zeile14("phone",_T("Das Handy leert sich"),_T("Sobald die App dort startet und Internet hat"))),knopf16(_T("Fertig"),"nka16",fensterZu14));return}
  if(a==="warten"){fenster14(_T("Der Code stimmt"),id,nkA(n+_T(" hat eingestellt, dass zwei Kontakte nötig sind. Sobald der zweite in den nächsten 24 Stunden seinen Code eingibt, wird gelöscht.")),knopf16(_T("Fertig"),"nka16",fensterZu14));return}
  throw new Error(m?m[1]==="0"?_T("Der Code war falsch. Er ist jetzt gesperrt."):_T("Der Code ist falsch. Übrige Versuche: ")+m[1]:a==="gesperrt"?_T("Zu viele falsche Codes. Dieser Code ist gesperrt."):_T("Dieser Code gilt nicht mehr."));
}
async function nkAufraeumen(id,chatWeg){
  me.nkFor={...me.nkFor};delete me.nkFor[id];
  if(chatWeg){
    if(open&&open.id===id)home();
    await delMsgs((await chatMsgs(id)).map(r=>r.mid));me.chats={...me.chats,[id]:false};delete lastInfo[id];
    if(!Object.values(me.groups||{}).some(g=>g.members.includes(id))){
      for(const k of ["contacts","verified","vby","vtime","tofu","tby","sess","chats","unread","profiles","profileSent","nick","olmc","pqa","pqc","sids","drafts","pinned","arch","reacts","ttl","firstOut","firstIn","vckSent","hrFrom","nkAsk"])if(me[k]&&id in me[k]){me[k]={...me[k]};delete me[k][id]}
      delete sess[id];
    }
    me.nk=(me.nk||[]).filter(k=>k.id!==id||k.st==="ok");
  }
  save();flushSave();if(!open)list();
}
{const s=$("send").onsubmit;$("send").onsubmit=async e=>{const c=open,t=$("text").value.trim();if(t&&nkErkannt(c,t)){e.preventDefault();return}return s(e)};
 const c0=chat;chat=async function(id,...a){const r=await c0.call(this,id,...a);if(open&&open.id===id&&(me.nkAsk||{})[id])nkAnfrage(id);return r};
 const b=$("blockrep").cloneNode(true);b.id="nkin16";b.querySelector("use").setAttribute("href","#i-key");b.lastChild.textContent=_T("Notfall-Code eingeben");$("blockrep").before(b);
 b.onclick=()=>{const id=open&&open.id,i=neu14("input");if(!id)return;i.type="text";i.autocomplete="off";i.autocapitalize="none";i.spellcheck=false;i.className="hri16";i.placeholder=_T("Drei Wörter");i.id="nkw16";
   fenster14(_T("Notfall-Code eingeben"),id,nkA(_T("Damit löschst du die ID von ")+who(id)+_T(". Du wirst vorher noch einmal gefragt.")),i,knopf16(_T("Weiter"),"nka16",()=>{const w=worte16(i.value);if(w.length!==3)return done(_T("Der Code besteht aus drei Wörtern."));nkFrage(id,w)}))};
 const f0=fillInfo;fillInfo=function(){f0();const c=open;$("nkin16").hidden=!c||!!c.gid||!(me.nkFor||{})[c.id]};}
$("nk16").onclick=nkSeite;
// ---------- Stiller Hilferuf ----------
// Auf der Sperre ist der Tresor zu. Darum liegt daneben ein kleiner Umschlag (hrx), den nur der Hilfe-Code öffnet. Darin steht,
// an wen es geht. Ist nichts eingestellt, liegt dort Zufall in gleicher Größe: Man sieht dem Gerät nicht an, ob es ihn gibt.
const HRN=16384;
const hrLeer=()=>{me.hrx={s:b64(rnd(16)),w:b64(rnd(60)),b:b64big(rnd(HRN+28))}};
async function hrKey(code,s){return crypto.subtle.importKey("raw",await OMC.argon2id({password:"onemessage-hilfe|"+code,salt:un64(s),parallelism:1,iterations:3,memorySize:65536,hashLength:32,outputType:"binary"}),"AES-GCM",false,["encrypt","decrypt"])}
const gcm16=async(k,d)=>{const n=rnd(12);return b64big(cat(n,new Uint8Array(await crypto.subtle.encrypt({name:"AES-GCM",iv:n},k,d))))};
const ungcm16=async(k,x)=>{const a=un64(x);return new Uint8Array(await crypto.subtle.decrypt({name:"AES-GCM",iv:a.slice(0,12)},k,a.slice(12)))};
const aes16=r=>crypto.subtle.importKey("raw",r,"AES-GCM",false,["encrypt","decrypt"]);
async function hrPack(){
  const h=me.hr;if(!h||!h.k){if(!me.hrx){hrLeer();save()}return}
  const l=[];for(const [id,x] of Object.entries(h.l)){if(!gut16(id))continue;const sid=await serverId(id),pq=await pqOf({id,sid}).catch(()=>null);l.push({id,sid,pub:me.contacts[id],k:x.r,pq:pq?b64big(pq):""})}
  const d=enc.encode(JSON.stringify({me:me.id,sid:mySid,t:h.t,l})),p=new Uint8Array(HRN);if(d.length>HRN-4)throw new Error(_T("Die Nachricht ist zu groß."));
  new DataView(p.buffer).setUint32(0,d.length);p.set(d,4);me.hrx={...me.hrx,b:await gcm16(await aes16(un64(h.k)),p)};save();
}
async function hrHit(code){
  const p=me&&me.hrx;if(!p||!code||code.length<6)return null;
  try{const k=await ungcm16(await hrKey(code,p.s),p.w),a=await ungcm16(await aes16(k),p.b),n=new DataView(a.buffer,a.byteOffset).getUint32(0);return JSON.parse(dec.decode(a.subarray(4,4+n)))}catch{return null}
}
let hrLauf=0;
async function hrTry(code){const o=await hrHit(code);if(!o)return false;hrGo(o);return true}
async function hrGo(o,probe){
  const lauf=++hrLauf,off=[...o.l],u=randomId(),s=Date.now();
  for(let v=0;v<120&&off.length&&lauf===hrLauf;v++){
    for(const x of [...off]){try{
      const inner=await gcm16(await aes16(un64(x.k)),enc.encode(JSON.stringify({u,s,t:o.t,p:probe?1:0}))),e={f:o.me,fs:o.sid,t:9,b:inner},pe={id:x.id,sid:x.sid,pub:x.pub,ohnepq:1};
      await put(x.sid,x.pq?await sealEnv2(pe,e,un64(x.pq)):await sealEnv(pe,e));off.splice(off.indexOf(x),1);pushCall({box:x.sid}).catch(()=>{});
    }catch(e){if(/Unbekannter Empf/.test(e&&e.message||""))off.splice(off.indexOf(x),1)}}
    if(off.length)await sleep(5000);
  }
  return !off.length;
}
async function hrIn(o){
  const f=o.f,k=typeof f==="string"&&me.contacts[f]&&!(me.blocked||{})[f]&&(me.hrFrom||{})[f];if(!k||typeof o.b!=="string")return false;
  const x=JSON.parse(dec.decode(await ungcm16(await aes16(un64(k)),o.b)));if(typeof x.t!=="string"||!MIDRE.test(x.u)||!Number.isInteger(x.s))return false;
  const t=x.t.replace(/\u0000/g,"").slice(0,500),kopf=x.p?"🆘 "+_T("Probe für den Hilferuf"):"🆘 "+_T("Hilferuf"),r=parse("\u0000from:"+f+"\n\u0000id:"+x.u+"|"+x.s+"\n"+kopf+"\n"+t);
  if(!r||r.from!==f||seenBefore(f,r))return false;
  const ok=await handle(f,r,()=>{});
  if(ok&&priv)fenster14(x.p?_T("Probe von ")+who(f):who(f)+_T(" braucht Hilfe"),f,nkA("„"+t+"“"),gruppe14(zeile14("timer",new Date(x.s).toLocaleString(LOC,{day:"2-digit",month:"2-digit",hour:"2-digit",minute:"2-digit"}),x.p?_T("Das ist nur ein Test"):_T("Still von der Sperre verschickt")),...(x.p?[]:[zeile14("shield",_T("Schreib nicht einfach zurück"),_T("Vielleicht liest jemand mit. Bei Lebensgefahr ruf die 110 oder 112."))])),knopf16(_T("Chat öffnen"),"nka16",()=>{fensterZu14();chat(f).catch(fail)}),knopf16(_T("Schließen"),"nkz16",fensterZu14));
  return ok;
}
async function hrAus(){
  for(const id of Object.keys((me.hr||{}).l||{}))nkSend(id,{k:"i"});
  delete me.hr;hrLeer();save();flushSave();fpUi16();
}
function hrSeite(entw){
  const h=me.hr,e=entw&&entw.l?entw:{l:Object.keys((h||{}).l||{}).filter(gut16),t:(h||{}).t||_T("Ich brauche Hilfe. Bitte ruf mich an oder hol Hilfe."),c:""};
  const in_=neu14("div","me151"),x=neu14("textarea"),p=neu14("input"),merk=()=>({l:e.l,t:x.value,c:p.value});
  x.value=e.t;x.maxLength=300;x.id="hrt16";p.type="password";p.autocomplete="new-password";p.maxLength=36;p.value=e.c;p.className="hri16";p.id="hrc16";p.placeholder=h?_T("Unverändert lassen"):_T("Ab 6 Zeichen");p.setAttribute("aria-label",_T("Hilfe-Code"));
  in_.append(nkA(_T("Gibst du diesen Code auf der Sperre ein, geht die Nachricht unbemerkt raus. Auf dem Bildschirm steht nur „Falsches Passwort“.")),neu14("h2","",_T("Hilfe-Code")),p,neu14("h2","",_T("Wer wird benachrichtigt?")),
    gruppe14(...e.l.map(id=>zeile14("",who(id),"",()=>hrSeite({...merk(),l:e.l.filter(y=>y!==id)}),{av:id,ohne:true,w:h&&h.l[id]?h.l[id].ok?_T("Bereit"):_T("Wartet"):_T("Neu")})),...(e.l.length<5?[zeile14("plus",_T("Kontakt hinzufügen"),"",()=>wahlKontakt16(_T("Wer soll es erfahren?"),e.l,id=>hrSeite({...merk(),l:[...e.l,id]})))]:[])),
    neu14("h2","",_T("Nachricht")),x,nkA(_T("Braucht Internet. Dein Standort wird nicht mitgeschickt. Bei Lebensgefahr ruf die 110 oder 112. Deine Kontakte brauchen mindestens Version 1.6. Im getarnten Taschenrechner geht der Code nicht.")));
  if(me.q&&me.q.mode==="pin")p.after(nkA(_T("Du entsperrst mit PIN: Nimm nur Zahlen, aber nicht deine PIN. Dann geht der Code auch dort.")));
  if(h)in_.append(gruppe14(zeile14("send2",_T("Probe schicken"),_T("Deine Kontakte sehen, dass es ein Test ist"),async()=>{done(_T("Probe wird geschickt …"));const o={me:me.id,sid:mySid,t:h.t,l:[]};for(const [id,y] of Object.entries(h.l))if(gut16(id)){const sid=await serverId(id),pq=await pqOf({id,sid}).catch(()=>null);o.l.push({id,sid,pub:me.contacts[id],k:y.r,pq:pq?b64big(pq):""})}done(await hrGo(o,true)?_T("Probe verschickt."):_T("Die Probe ging nicht raus."))},{ohne:true}),
    zeile14("trash",_T("Hilferuf ausschalten"),"",async()=>{await hrAus();seiteWeg14();done(_T("Hilferuf ist aus."))},{rot:true,ohne:true})));
  seite14(_T("Stiller Hilferuf"),_T("Speichern"),()=>hrSpeichern(merk()).catch(fail),seiteWeg14,in_);
}
async function hrSpeichern(e){
  const h=me.hr,t=e.t.trim(),b=$("s14go");
  if(!e.l.length)throw new Error(_T("Wähle mindestens einen Kontakt."));if(!t)throw new Error(_T("Schreib eine Nachricht."));
  if(!h&&!e.c||e.c&&e.c.length<6)throw new Error(_T("Der Hilfe-Code braucht mindestens 6 Zeichen."));
  b.disabled=true;
  try{
    if(e.c){
      if(await readKey(e.c).then(()=>true,()=>false))throw new Error(_T("Der Hilfe-Code muss anders sein als dein Passwort."));
      if(await panicHit(e.c))throw new Error(_T("Der Hilfe-Code muss anders sein als dein Notfall-Code."));
      if(me.q&&me.q.v===2&&await quickTag(e.c,me.q.salt)===me.q.tag)throw new Error(_T("Nimm einen anderen Hilfe-Code, er ist deiner PIN zu ähnlich."));
    }
    const k=h?un64(h.k):rnd(32),l={};for(const id of e.l)l[id]=(h&&h.l[id])||{r:b64(rnd(32)),ok:0};
    for(const id of Object.keys((h||{}).l||{}))if(!l[id])nkSend(id,{k:"i"});
    if(!me.hrx)hrLeer();
    if(e.c){const s=b64(rnd(16));me.hrx={...me.hrx,s,w:await gcm16(await hrKey(e.c,s),k)}}
    me.hr={k:b64(k),t,l};for(const id of e.l)if(!l[id].ok)nkSend(id,{k:"h",r:l[id].r});
    await hrPack();flushSave();fpUi16();seiteWeg14();done(_T("Hilferuf gespeichert. Merk dir den Code gut."));
  }finally{b.disabled=false}
}
$("hr16").onclick=()=>hrSeite();
{const e0=enter;enter=async function(...a){const r=await e0.apply(this,a);if(!me.hrx){hrLeer();save()}setTimeout(()=>{if(!priv)return;hrPack().catch(()=>{});
   // Kontakte, die blockiert oder nicht mehr geprüft sind, verlieren ihren Platz.
   const weg=(me.nk||[]).filter(k=>!gut16(k.id)||k.st==="weg");if(weg.length)nkSync(me.nk.filter(k=>!weg.includes(k)),me.nkNeed).catch(()=>{});
   for(const [id,x] of Object.entries((me.hr||{}).l||{}))if(!x.ok&&gut16(id))nkSend(id,{k:"h",r:x.r})},4000);return r};
 const f=fpUi16;fpUi16=function(){f();const n=(me&&me.nk||[]).length;$("nk16s").textContent=n?nkFertig().length+_T(" von ")+n+_T(" bereit"):_T("Aus");$("hr16s").textContent=me&&me.hr?_T("An"):_T("Aus")};}
// ---------- Warnung bei neuem Gerät ----------
// Holt jemand die ID mit einer Sicherung auf ein anderes Gerät, lehnt der Server die Anmeldung hier ab. Ab Werk aus.
async function ngPruef(){
  if(!setting("newDevWarn")||!priv||me.ngOk||me.ngAn||!me.chain||!me.chain.ok||me.rs&&!me.rs.a)return;
  let nein=false;me.ngAn=1;try{await reauth()}catch(e){nein=/Anmeldung/.test(e&&e.message||"")}
  delete me.ngAn;if(!nein||!priv)return;me.ngAt=me.ngAt||Date.now();save();ngFenster();
}
function ngFenster(){
  fenster14(_T("Deine ID ist auf einem neuen Gerät"),null,nkA(_T("Jemand hat sie mit deiner ID-Sicherung geöffnet. Alte Chats sieht er dort nicht, neue Nachrichten schon. Dieses Handy ist jetzt abgemeldet.")),
    gruppe14(zeile14("timer",_T("Bemerkt: ")+new Date(me.ngAt).toLocaleString(LOC,{day:"2-digit",month:"2-digit",hour:"2-digit",minute:"2-digit"}),"")),
    knopf16(_T("Das war ich nicht"),"nkr16",()=>{fensterZu14();ngHilfe()}),knopf16(_T("Das war ich"),"nkz16",()=>{me.ngOk=1;save();fensterZu14();done(_T("Alles gut. Du kannst dieses Handy jetzt leeren: Einstellungen, Sicherheit, Für den Notfall."))}));
}
function ngHilfe(){
  const in_=neu14("div","me151"),h=nkFertig();
  in_.append(nkA(_T("Wer deine ID geöffnet hat, brauchte deine Sicherungs-Datei, den Code dazu und dein Passwort. Er kann jetzt als du schreiben.")),neu14("h2","",_T("Das kannst du tun")),
    gruppe14(zeile14("chat",_T("Sag deinen Kontakten Bescheid"),_T("Am Telefon oder persönlich, nicht über diese App")),zeile14("users",_T("Lass die ID löschen"),h.length?_T("Dein Notfall-Kontakt kann das mit seinem Code: ")+h.map(k=>who(k.id)).join(", "):_T("Das geht nur über einen Notfall-Kontakt oder auf dem anderen Gerät")),zeile14("plus",_T("Leg danach eine neue ID an"),_T("Mit einem neuen Passwort und einer neuen Sicherung"))),
    nkA(_T("Hast du die Sicherung selbst zurückgeholt? Dann ist alles in Ordnung.")));
  seite14(_T("Das war ich nicht"),_T("Fertig"),seiteWeg14,null,in_);
}
// ---------- Anderer Schlüssel bei einem Kontakt ----------
// Eine ID ist fest an ihren Schlüssel gebunden, auch nach einem Umzug auf ein neues Handy. Nennt der Server plötzlich einen
// anderen, stimmt etwas nicht. Die App nimmt ihn nie an. Bis 1.5.1 stand das nur in einer kurzen Fehlermeldung.
function kal16(id){return !!(me&&me.kal&&me.kal[id])}
function kalSetz(id){if(kal16(id))return;me.kal={...me.kal,[id]:Date.now()};save();if(open&&open.id===id){gate();render(open).catch(()=>{})}else if(!open&&priv)list()}
function kalWeg(id){if(!kal16(id))return;me.kal={...me.kal};delete me.kal[id];save();const k=document.querySelector("#msgs>.ks16");if(k)k.remove();if(open){$("peersub").classList.remove("kw16");gate();if(!$("info").hidden)fillInfo()}}
async function kalSchau(id,sid){
  const k=(me.olmc||{})[id];if(!k||isSup(id))return null;const r=await api("olm_identity",{p_id:sid||await serverId(id)});if(!r||typeof r.ik!=="string")return null;
  const gleich=r.ik===k.ik&&r.sk===k.sk;if(!gleich)kalSetz(id);return gleich;
}
function kalFenster(id){
  const n=who(id);
  fenster14(_T("Anderer Schlüssel bei ")+n,id,gruppe14(zeile14("key",_T("Das passiert normal nicht"),_T("Auch ein neues Handy behält den alten Schlüssel")),zeile14("shield",_T("Vielleicht will jemand mitlesen"),_T("Deine App hat den neuen Schlüssel nicht angenommen")),zeile14("chat",_T("Frag kurz nach"),_T("Beim Treffen oder am Telefon, nicht hier im Chat"))),
    knopf16(n+_T(" neu prüfen"),"nka16",()=>{fensterZu14();info(true);toSafety()}),knopf16(_T("Noch mal nachsehen"),"nkz16",async()=>{fensterZu14();try{const g=await kalSchau(id);if(g){kalWeg(id);done(_T("Es ist wieder der richtige Schlüssel."))}else done(_T("Es ist immer noch der andere Schlüssel."))}catch(e){fail(e)}}));
}
function kalKarte(){
  const c=open,alt=document.querySelector("#msgs>.ks16");if(!c||c.gid||!kal16(c.id)){if(alt)alt.remove();return}
  if(alt&&alt===$("msgs").lastElementChild)return;if(alt)alt.remove();
  const k=neu14("div","ks16"),i=neu14("i"),n=neu14("div"),b=neu14("button","",_T("Was heißt das?"));k.setAttribute("role","alert");i.innerHTML=icon("key");b.type="button";b.onclick=()=>kalFenster(c.id);
  n.append(neu14("b","",_T("Anderer Schlüssel bei ")+who(c.id)),neu14("small","",_T("Schreiben ist gesperrt, bis ihr euch neu geprüft habt.")),b);k.append(i,n);$("msgs").append(k);$("msgs").scrollTop=$("msgs").scrollHeight;
}
{const g0=gate;gate=function(){g0();const c=open;if(!c||!c.keys||c.gid)return;const a=kal16(c.id);$("peersub").classList.toggle("kw16",a);if(!a)return;
   $("peersub").textContent=_T("Anderer Schlüssel · Nicht geprüft");$("vtofu").hidden=true;$("vtext").textContent=_T("Der Schlüssel passt nicht mehr.");$("vgo").textContent=_T("Neu prüfen");$("vgo").classList.remove("soft")};
 const r0=render;render=async function(c){const r=await r0(c);kalKarte();return r};
 const v0=$("vgo").onclick;$("vgo").onclick=()=>open&&!open.gid&&kal16(open.id)?kalFenster(open.id):v0();
 const a0=afterVerify;afterVerify=function(id){kalWeg(id);return a0(id)};
 const e0=chatRow;chatRow=function(k,...a){const r=e0(k,...a);if(r&&kal16(k)&&!(me.groups||{})[k]){const n=r.querySelector(".name")||r;let l=r.querySelector(".last");if(!l){l=neu14("small","last");n.append(l)}l.textContent=_T("Anderer Schlüssel, bitte prüfen");l.classList.add("kl16");l.classList.remove("prev16");const v=r.querySelector(".vf");if(v)v.classList.remove("vf")}return r};}
