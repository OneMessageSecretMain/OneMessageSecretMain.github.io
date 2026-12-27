// ---------- Version 1.7, zweiter Teil: Kontakt löschen ----------
// Vom Gerät verschwinden Chat, Name, Bild und Verifizierung. Die technischen Schlüssel der Verbindung bleiben verschlüsselt liegen,
// sonst könnte die App eine neue Nachricht der Person nicht mehr lesen und sie ginge unbemerkt verloren.
const weg17=id=>!!(me.weg||{})[id];
function konten17(){return Object.keys(me.contacts||{}).filter(id=>!weg17(id))}
const gemein17=id=>Object.values(me.groups||{}).some(g=>g.members.includes(id)&&g.members.includes(me.id));
const ohne17=(id,felder)=>{for(const k of felder)if(me[k]&&id in me[k]){me[k]={...me[k]};delete me[k][id]}};
async function kontaktWeg(id){
  const x=(me.nkFor||{})[id];
  // Wer sich auf mich als Notfall-Kontakt verlässt, muss wissen, dass ich es nicht mehr bin.
  if(x&&!(me.fort||{})[id])try{await send(await pair(id),REACT+JSON.stringify({id:randomId(),e:NK16,k:"x",s:x.s}),true)}catch(e){if(netErr(e))throw e}
  const gem=gemein17(id),fort=!!(me.fort||{})[id];
  me.weg={...me.weg,[id]:1};if(open&&open.id===id)home();clWeg17(id);
  ohne17(id,["nkFor","nkAsk","chats","unread","nick","drafts","pinned","arch","reacts","ttl","muted","mentioned","firstOut","firstIn","vckSent","nkAllTo","kal","pending","owe","kzeit","wieder"]);
  if(!gem)ohne17(id,["verified","vtime","tofu","profiles","profileSent"]);
  if(fort&&!gem){ohne17(id,["contacts","olmc","sids","sess","pqa","pqc","vby","tby","nkWatch","hrFrom","fort","weg"]);delete sess[id]}
  save();await delMsgs((await chatMsgs(id)).map(r=>r.mid));delete lastInfo[id];delete previews[id];flushSave();if(!open)list();
}
const seiteZeig17=f=>{fensterZu14();f()};
function kontaktFrage17(id){
  const n=who(id),nk=(me.nk||[]).some(k=>k.id===id&&k.st!=="weg"),hr=!!((me.hr||{}).l||{})[id];
  if(nk||hr)return fenster14(n+_T(" löschen?"),id,nkA(nk?n+_T(" ist dein Notfall-Kontakt. Entferne die Person zuerst dort. Dafür brauchst du dein Passwort."):n+_T(" bekommt deinen stillen Hilferuf. Entferne die Person zuerst dort. Dafür brauchst du dein Passwort.")),
    knopf16(nk?_T("Notfall-Kontakte öffnen"):_T("Hilferuf öffnen"),"nka16",()=>seiteZeig17(nk?nkSeite:hrSeite)),knopf16(_T("Abbrechen"),"nkz16",()=>fensterZu14()));
  const los=blockieren=>async()=>{fensterZu14();try{await kontaktWeg(id);if(blockieren)setBlock(id,true);if(!open)list();done(blockieren?_T("Kontakt gelöscht und blockiert."):_T("Kontakt gelöscht."))}catch(e){fail(e)}};
  const z=[zeile14("trash",_T("Von diesem Gerät gelöscht"),_T("Chat, Name, Bild und Verifizierung"))];
  if((me.nkFor||{})[id])z.push(zeile14("shield",_T("Du bist Notfall-Kontakt von ")+n,_T("Das endet damit. Die Person wird darüber informiert.")));
  else if(!(me.fort||{})[id])z.push(zeile14("chat",n+_T(" wird nicht benachrichtigt"),setting("blockUnknown")?_T("Neue Nachrichten kommen nicht an, weil du Unbekannte blockierst"):_T("Eine neue Nachricht von ")+n+_T(" erscheint als Anfrage")));
  if(gemein17(id))z.push(zeile14("users",_T("Ihr bleibt in gemeinsamen Gruppen"),_T("Dort sind Name und Verifizierung weiter sichtbar")));
  fenster14(n+_T(" löschen?"),id,gruppe14(...z),knopf16(_T("Kontakt löschen"),"nkr16",los(false)),...((me.blocked||{})[id]||(me.fort||{})[id]?[]:[knopf16(_T("Löschen und blockieren"),"nkz16",los(true))]),knopf16(_T("Abbrechen"),"nkz16",()=>fensterZu14()));
}
$("kweg17").onclick=()=>{const c=open;if(c&&!c.gid)kontaktFrage17(c.id)};
// Nach dem Löschen kennt die Person mich weiter als verifiziert und darf mehrere Nachrichten schicken, bevor ich annehme.
function wieder17(f){const n=(me.wieder||{})[f]||0;if(!n)return false;me.wieder={...me.wieder,[f]:n-1};save();return true}
{const h0=handle;handle=async function(f,r,rc){
  if(!weg17(f))return h0(f,r,rc);
  const gem=gemein17(f);
  if(r.group)return gem?h0(f,r,rc):false;
  if(r.nk)return ["x","c","i","j"].includes(r.nk.k)?h0(f,r,rc):false;
  if(r.vck)return stumm17(()=>h0(f,r,rc));
  if(r.tck)return stumm17(()=>h0(f,r,rc));
  if(r.profile){if(gem)return h0(f,r,rc);return learnPq17(f,r.profile)}
  if(r.rcpt||r.del||r.part||r.edit)return gem?h0(f,r,rc):false;
  if(r.vok||r.jrq||r.typing||r.vote||r.react||!r.u||typeof r.text!=="string")return false;
  if(setting("blockUnknown")||Object.keys(me.pending||{}).length>=30)return false;
  me.weg={...me.weg};delete me.weg[f];me.pending={...me.pending,[f]:true};me.wieder={...me.wieder,[f]:50};ohne17(f,["firstIn"]);save();
  if(r.text.startsWith("\u0000")||r.text===VTXT||r.text===FTXT)r.text=_T("Anhang nicht empfangen, weil ihr nicht mehr verifiziert seid.");
  return h0(f,r,rc);
}}
// Meldungen wie „hat dich verifiziert“ gehören nicht zu jemandem, den ich gelöscht habe.
async function stumm17(f){const t=toast;toast=()=>{};try{return await f()}finally{toast=t}}
function learnPq17(f,x){try{if(x.q&&un64(x.q.k).length===1184&&x.q.a<Date.now()+864e5&&(!(me.pqa||{})[f]||x.q.a>me.pqa[f].at)){me.pqa={...me.pqa,[f]:{pk:x.q.k,at:x.q.a}};save()}}catch{}return false}
// Verifiziert oder bestätigt mich jemand noch einmal, hatte er mich vielleicht gelöscht. Dann bekommt er mein Profil neu.
{const v0=vokIn,t0=tckIn,c0=vckIn,vor=f=>!!(me.vby||{})[f]||!!(me.tby||{})[f],nochmal=async(f,x,g)=>{const alt=vor(f),r=await g(f,x);if(alt&&!weg17(f)&&mineOk(f)){ohne17(f,["profileSent"]);save();shareProfile(await pair(f)).catch(()=>{})}return r};
 vokIn=async function(f,x){return nochmal(f,x,v0)};tckIn=async function(f,x){return nochmal(f,x,t0)};vckIn=async function(f,x){return nochmal(f,x,c0)}}
// ---------- Anfrage: annehmen, ablehnen, blockieren ----------
$("reqno").onclick=async()=>{const c=open;if(!c||c.gid)return;try{await kontaktWeg(c.id);done(_T("Anfrage abgelehnt."))}catch(e){fail(e)}};
function anfrage17(an){
  const m=$("msgs"),alt=m.querySelector(".anf17");if(!an){if(alt)alt.remove();return}if(alt)return;
  const k=neu14("div","anf17"),a=neu14("span","avatar"),id=open.id;paint(a,id);
  k.append(a,neu14("b","tt14",_T("Neue Anfrage")),neu14("p","",who(id)+_T(" möchte dir schreiben. Deinen Namen und dein Bild sieht die Person erst, wenn du annimmst.")));m.prepend(k);m.scrollTop=0;
}
// ---------- Gelöschte IDs ----------
// Sagt der Server beim Senden, dass es den Empfänger nicht gibt, fragt die App noch einmal nach. Erst dann gilt die ID als gelöscht.
async function fortPruef(peer,e,immer){
  if(!immer&&!/Unbekannter Empfänger/.test(e&&e.message||""))return e;
  const sid=peer.sid||await serverId(peer.id),k=await api("get_key",{p_id:sid}).catch(()=>1);if(k)return e;
  fortSetz(peer.id);return Object.assign(new Error(_T("Diese ID gibt es nicht mehr.")),{fort:1,still:1});
}
function fortSetz(id){if((me.fort||{})[id])return;me.fort={...me.fort,[id]:Date.now()};save();if(open&&open.id===id)gate()}
const fort17=id=>!!(me.fort||{})[id];
async function fortNeu(c){
  const ids=(c.gid?((me.groups[c.gid]||{}).members||[]):[c.id]).filter(fort17);let da=false;
  for(const id of ids){const k=await serverId(id).then(s=>api("get_key",{p_id:s})).catch(()=>null);if(k&&(!me.contacts[id]||k===me.contacts[id])){ohne17(id,["fort"]);da=true}}
  if(da){save();if(open===c)await chat(c.id)}
}
async function peers17(g){
  return (await Promise.all(g.members.filter(x=>x!==me.id&&!fort17(x)).map(x=>pair(x).catch(e=>{if(e&&e.nix){fortSetz(x);return null}throw e})))).filter(Boolean);
}
// Nachricht an alle in der Gruppe: Gelöschte IDs werden übersprungen, ein Fehler bei einer Person hält die anderen nicht auf.
async function anAlle17(ids,plain){
  let err=null;for(const id of ids)if(id!==me.id&&!fort17(id))try{await send(await pair(id),plain)}catch(e){if(e&&e.nix)fortSetz(id);else if(!(e&&e.fort))err=err||e}
  if(err)throw err;
}
$("fortgo").onclick=()=>{const c=open;if(c&&!c.gid)kontaktFrage17(c.id)};
{const g0=gate;gate=function(){
  g0();const c=open;if(!c||!c.keys)return;
  const inInfo=!$("info").hidden,pend=!c.gid&&!!(me.pending||{})[c.id]&&!(me.blocked||{})[c.id],weg=!c.gid&&fort17(c.id)&&!(me.blocked||{})[c.id];
  anfrage17(pend&&!weg);$("fortbar").hidden=!weg||inInfo;
  if(weg){
    for(const x of ["send","vbar","firstbar","reqbar","erst14"])$(x).hidden=true;paint($("fortav"),c.id);
    $("forttext").textContent=_T("Du kannst ")+who(c.id)+_T(" nicht mehr schreiben. Der Chat bleibt, bis du ihn löschst.");
  }
}}
// ---------- Gruppen ----------
function gruppeWeg17(gid){
  ohne17(gid,["groups","unread","drafts","pinned","arch","reacts","ttl","muted","mentioned","joinReq"]);delete previews[gid];delete lastInfo[gid];clWeg17(gid);save();
  chatMsgs(gid).then(m=>delMsgs(m.map(r=>r.mid))).then(()=>flushSave()).catch(()=>{});if(open&&open.id===gid)home();else if(!open&&priv)list();
}
// Reste früherer Versionen: Nachrichten von Gruppen, in denen man nicht mehr ist, und von gelöschten Kontakten.
const rest17=chat=>/^[A-Za-z0-9+\/]{16}$/.test(chat)?!(me.groups||{})[chat]:weg17(chat);
{const l0=learnGroup;learnGroup=function(g,s){
  const vor=g&&(me.groups||{})[g.g],r=l0(g,s),nach=vor&&(me.groups||{})[g.g];
  if(vor&&!nach)toast(_T("Du bist nicht mehr in der Gruppe „")+vor.name+_T("“. Der Verlauf wurde gelöscht."));
  else if(nach&&nach.name!==vor.name&&open&&open.gid===g.g){$("peer").textContent=nach.name;if(!$("info").hidden)fillInfo()}
  return r}}
$("gedit14").onclick=()=>{
  const c=open,g=c&&c.gid&&me.groups[c.gid];if(!g)return;
  const n=neu14("input","hri16 gn17"),t=neu14("textarea"),ok=neu14("button","kn14",_T("Speichern"));
  n.id="gn17";n.maxLength=30;n.value=g.name;n.placeholder=_T("Name der Gruppe");n.autocomplete="off";n.setAttribute("aria-label",_T("Name der Gruppe"));
  t.maxLength=200;t.placeholder=_T("Worum geht es in der Gruppe?");t.value=g.d||"";t.setAttribute("aria-label",_T("Beschreibung"));ok.type="button";
  ok.onclick=async()=>{
    const jetzt=me.groups[c.gid],name=safeName(n.value).slice(0,30).trim(),d=cleanText(t.value,200);if(!jetzt||!isAdm(jetzt,me.id))return fensterZu14();
    if(!n.value.trim())return n.focus();if(!name)return fail(new Error(_T("Dieser Name ist nicht erlaubt.")));
    const nn=name!==jetzt.name,dd=d!==(jetzt.d||"");fensterZu14();if(open!==c||!nn&&!dd)return;
    gChange(c.gid,{...(nn?{name,nv:(jetzt.nv||0)+1}:{}),...(dd?{d}:{})});
    try{await announce(c.gid,jetzt.members,nn?"Gruppenname geändert":"Beschreibung geändert");done(_T("Gruppe gespeichert."))}catch(e){fail(e)}
    if(open===c){await chat(c.gid).then(()=>info(true)).catch(fail)}
  };
  fenster14(g.name,c.gid,gruppe14(zeile14("photo",_T("Gruppenbild ändern"),"",()=>{fensterZu14();picking=Date.now();$("gpicfile").click()})),n,t,ok);
};
// ---------- Mehrere Nachrichten auswählen ----------
let wahl17=null;
const wahlRec=()=>wahl17?[...wahl17.c.bubbles.values()].map(e=>e.rec).filter(r=>r&&wahl17.an.has(r.mid)).sort((a,b)=>atOf(a)-atOf(b)):[];
const wahlEl=()=>[...$("msgs").children].filter(e=>e.classList.contains("msg")&&!e.classList.contains("sys")&&e.rec);
function wahlAus17(){if(!wahl17)return;wahl17=null;$("chat").classList.remove("w17");$("wahl17k").hidden=$("wahl17u").hidden=true;const l=$("msgs").querySelector(".wl17");if(l)l.remove()}
function wahlMal17(){
  if(!wahl17)return;const m=$("msgs"),els=wahlEl(),da=new Set(els.map(e=>e.rec.mid));for(const x of wahl17.an)if(!da.has(x))wahl17.an.delete(x);
  let l=m.querySelector(".wl17");if(!l){l=neu14("div","wl17");m.prepend(l)}
  const o=m.getBoundingClientRect().top-m.scrollTop;
  l.replaceChildren(...els.map(e=>{const b=neu14("button",wahl17.an.has(e.rec.mid)?"an":""),r=e.getBoundingClientRect();b.type="button";b.setAttribute("role","checkbox");b.setAttribute("aria-checked",String(wahl17.an.has(e.rec.mid)));b.setAttribute("aria-label",(e.rec.mine?_T("Du"):who(e.rec.peer))+": "+preview(e.rec));if(wahl17.an.has(e.rec.mid))b.innerHTML=icon("check");b.style.top=(r.top-o+r.height/2-12)+"px";b.dataset.m=e.rec.mid;return b}));
  const n=wahl17.an.size,rs=wahlRec();$("wahl17n").textContent=n?n+_T(" ausgewählt"):_T("Auswählen");
  $("wahl17w").disabled=!n||!rs.every(r=>canFwd(r)&&!stuck(r));$("wahl17l").disabled=!n;
}
function wahlAn17(c,mid){
  if(!$("findbar").hidden)findClose();editOff(c);wahl17={c,an:new Set(mid?[mid]:[])};$("chat").classList.add("w17");$("wahl17k").hidden=$("wahl17u").hidden=false;wahlMal17();
}
$("mehr17").onclick=()=>{const el=selected,c=open;if(!el||!c||!el.rec)return;closeSheet();wahlAn17(c,el.rec.mid)};
$("wahl17x").onclick=()=>wahlAus17();
$("wahl17a").onclick=()=>{if(!wahl17)return;const alle=wahlEl().map(e=>e.rec.mid);wahl17.an=new Set(wahl17.an.size===alle.length?[]:alle);wahlMal17()};
// Während der Auswahl gehört jedes Tippen der Auswahl, nicht der Nachricht.
for(const n of ["pointerdown","pointerup","touchstart","touchmove","touchend","contextmenu"])$("chat").addEventListener(n,e=>{if(wahl17&&$("msgs").contains(e.target)){e.stopPropagation();if(n==="contextmenu")e.preventDefault()}},{capture:true,passive:n!=="contextmenu"});
$("chat").addEventListener("click",e=>{
  if(!wahl17||!$("msgs").contains(e.target))return;e.stopPropagation();e.preventDefault();
  const k=e.target.closest(".wl17 button"),el=k?null:wahlEl().find(x=>{const r=x.getBoundingClientRect();return e.clientY>=r.top-2&&e.clientY<=r.bottom+2}),mid=k?k.dataset.m:el&&el.rec.mid;
  if(!mid)return;if(wahl17.an.has(mid))wahl17.an.delete(mid);else wahl17.an.add(mid);wahlMal17();
},true);
addEventListener("resize",()=>wahlMal17());
{const r0=render;render=async function(c){const r=await r0(c);if(wahl17&&wahl17.c===c)wahlMal17();return r};
 const h0=home;home=function(...a){wahlAus17();return h0.apply(this,a)};const i0=info;info=function(...a){wahlAus17();return i0.apply(this,a)};
 const z0=zurueck14;zurueck14=function(){if(z0())return true;if(wahl17){wahlAus17();return true}return false}}
function weiter17(recs){
  if(!recs.length||!recs.every(canFwd))return;const texte=recs.map(r=>r.text);
  const gs=Object.keys(me.groups||{}).filter(g=>!clAn17(g)),ids=konten17().filter(id=>!(me.blocked||{})[id]&&!(me.pending||{})[id]&&!fort17(id)&&!clAn17(id)&&trustLoose(id)).sort((x,y)=>who(x).localeCompare(who(y),"de"));
  const go=async key=>{$("cardpick").hidden=true;try{await chat(key);const c=open;if(!c||c.id!==key)return;for(const t of texte)await post(c,t);if(!c.gid)markChat(c.id)}catch(err){fail(err)}};
  const rows=[...ids.map(id=>mrow(id,who(id)!==id?id:"",()=>go(id))),...gs.map(g=>mrow(g,(me.groups[g].members||[]).length+_T(" Mitglieder"),()=>go(g)))];
  $("cpt").textContent=_T("Weiterleiten");$("cpp").textContent=texte.length>1?_T("Niemand sieht, von wem die Nachrichten kamen."):_T("Niemand sieht, von wem die Nachricht kam.");
  $("cplist").replaceChildren(...(rows.length?rows:[Object.assign(document.createElement("p"),{className:"cpempty",textContent:_T("Noch keine verifizierten oder bestätigten Kontakte.")})]));
  cpAuf14(2);
}
$("fwdbtn").onclick=()=>{const el=selected,c=open;if(!el||!c)return;closeSheet();if(canFwd(el.rec))weiter17([el.rec])};
$("wahl17w").onclick=()=>{const r=wahlRec();wahlAus17();weiter17(r)};
$("wahl17l").onclick=()=>{
  const c=wahl17&&wahl17.c,r=wahlRec();if(!c||!r.length)return;const n=r.length;
  const hier=async()=>{fensterZu14();wahlAus17();try{await weg15(r,n===1?_T("Nachricht gelöscht"):n+_T(" Nachrichten gelöscht"),async()=>{await refreshLast(c.id);if(open===c)await render(c)});for(const x of r)dropBubble(x.mid);await refreshLast(c.id);if(open===c)daySeps()}catch(e){fail(e)}};
  if(!r.every(x=>x.mine&&x.u))return hier();
  const alle=async()=>{fensterZu14();wahlAus17();try{
    const us=r.map(x=>x.u);for(const id of chatPeers(c))for(let i=0;i<us.length;i+=50)sendCtl(id,DEL+JSON.stringify(us.slice(i,i+50)));
    await delMsgs(r.map(x=>x.mid));for(const x of r)dropBubble(x.mid);await refreshLast(c.id);if(open===c)daySeps();done(_T("Bei dir gelöscht. Die anderen bekommen Bescheid."))}catch(e){fail(e)}};
  fenster14(n===1?_T("Nachricht löschen?"):n+_T(" Nachrichten löschen?"),null,knopf16(_T("Für alle löschen"),"nkr16",alle),knopf16(_T("Nur bei mir löschen"),"nkz16",hier),knopf16(_T("Abbrechen"),"nkz16",()=>fensterZu14()));
};
// ---------- Chat-Schloss ----------
// Schützt einzelne Chats, wenn jemand die offene App in der Hand hat. Die Prüfwerte liegen im verschlüsselten Speicher der App.
// me.cl: a=0 eine PIN für alle, a=1 eigene PIN je Chat; s Salz; h Prüfwert der gemeinsamen PIN; l {Chat: Prüfwert oder 1}
const clAn17=k=>!!(((me&&me.cl)||{}).l||{})[k],clAuf=new Set();
const clKeys17=()=>Object.keys(((me.cl||{}).l)||{}).filter(k=>(me.groups||{})[k]||me.contacts[k]&&!weg17(k));
const clHash=async p=>b64(await OMC.argon2id({password:"onemessage-chat|"+p,salt:un64(me.cl.s),parallelism:1,iterations:3,memorySize:65536,hashLength:32,outputType:"binary"}));
function clNeu(a){if(!me.cl)me.cl={a,s:b64(rnd(16)),l:{}}}
function clWeg17(k){clAuf.delete(k);if(!clAn17(k))return;const l={...me.cl.l};delete l[k];if(Object.keys(l).length)me.cl={...me.cl,l};else delete me.cl;save()}
let clRuf=null,clFalsch=0;
{const z=fensterZu14;fensterZu14=function(){z();const r=clRuf;clRuf=null;if(r)r()}}
const pinFeld17=(id,t)=>{const i=neu14("input","hri16 pin17");i.id=id;i.type="password";i.inputMode="numeric";i.autocomplete="off";i.maxLength=12;i.placeholder=t;i.setAttribute("aria-label",t);i.addEventListener("input",()=>{i.value=i.value.replace(/\D/g,"")});return i};
const still17=()=>Object.assign(new Error(""),{still:1});
// Fragt nach der PIN. ziel: dieser Chat soll aufgehen; ohne ziel: der Chat, zu dem die PIN gehört. Liefert den Chat oder "" für alle.
function clFrage(ziel){
  return new Promise((ja,nein)=>{
    const eine=me.cl.a===0,f=neu14("form","pw17"),i=pinFeld17("clp17",_T("Chat-PIN")),go=knopf16(_T("Öffnen"),"nka16",null);go.type="submit";go.onclick=null;
    const zu=()=>nein(still17());
    f.append(i,go,knopf16(_T("PIN vergessen?"),"nkz16",()=>{fensterZu14();clVergessen().catch(fail)}));
    f.onsubmit=async e=>{e.preventDefault();if(!i.value||go.disabled)return;go.disabled=true;
      const h=await clHash(i.value);if(clRuf!==zu)return;
      const k=eine?h===me.cl.h?"":null:ziel?me.cl.l[ziel]===h?ziel:null:(clKeys17().find(x=>me.cl.l[x]===h)??null);
      if(k!==null){clFalsch=0;clRuf=null;for(const x of eine?clKeys17():[k])clAuf.add(x);fensterZu14();return ja(k)}
      i.value="";go.disabled=false;if(++clFalsch>=5)return lock();fail(new Error(_T("Falsche PIN.")));i.focus()};
    fenster14(eine?_T("Gesperrte Chats"):_T("Gesperrter Chat"),null,nkA(eine?_T("Gib deine Chat-PIN ein."):_T("Gib die PIN des Chats ein, den du öffnen möchtest.")),f);clRuf=zu;setTimeout(()=>{if(clRuf===zu)i.focus()},250);
  });
}
// Neue PIN festlegen. Liefert den Prüfwert oder null.
function clPinNeu(titel,av,text,knopf,oben){
  return new Promise(ja=>{
    const f=neu14("form","pw17"),i=pinFeld17("cln17",text),j=pinFeld17("clw17",_T("PIN wiederholen")),go=knopf16(knopf,"nka16",null);go.type="submit";go.onclick=null;
    const zu=()=>ja(null);f.append(i,j,go);
    f.onsubmit=async e=>{e.preventDefault();if(go.disabled)return;const p=i.value;
      if(!/^\d{4,12}$/.test(p))return fail(new Error(_T("Die Chat-PIN braucht 4 bis 12 Ziffern.")));if(pinEinfach17(p))return fail(new Error(_T("Diese PIN ist zu leicht zu erraten.")));
      if(p!==j.value)return fail(new Error(_T("Die beiden Eingaben sind verschieden.")));
      go.disabled=true;if(oben)oben.vor();const h=await clHash(p);if(clRuf!==zu)return;
      if(oben&&oben.belegt(h)){go.disabled=false;return fail(new Error(_T("Diese PIN gehört schon zu einem anderen Chat. Nimm eine andere.")))}
      clRuf=null;fensterZu14();ja(h)};
    fenster14(titel,av,...(oben&&oben.wahl?[oben.wahl]:[]),f);clRuf=zu;
  });
}
const clBelegt=ohne=>h=>me.cl.a===1&&Object.entries(me.cl.l).some(([k,v])=>k!==ohne&&v===h);
const nm17=k=>(me.groups||{})[k]?me.groups[k].name:who(k);
const artWahl17=(a,fn)=>gruppe14(nkWahl(_T("Eine PIN für alle"),_T("Öffnet alle gesperrten Chats auf einmal"),a===0,()=>fn(0)),nkWahl(_T("Eigene PIN für jeden Chat"),_T("Jede PIN öffnet nur ihren Chat"),a===1,()=>fn(1)));
function clRein(k,h){
  if(me.cl.a===0&&h)me.cl.h=h;me.cl={...me.cl,l:{...me.cl.l,[k]:me.cl.a===0?1:h}};clAuf.add(k);delete previews[k];ohne17(k,["arch","pinned"]);save();flushSave();
  done(_T("Chat gesperrt."));if(open&&open.id===k&&!$("info").hidden)fillInfo();
}
async function clSperren(k){
  const n=nm17(k);
  if(!clKeys17().length){
    let a=0;delete me.cl;
    const h=await clPinNeu(n+_T(" sperren"),k,_T("Neue Chat-PIN"),_T("Chat sperren"),{wahl:artWahl17(0,x=>{a=x}),vor:()=>{delete me.cl;clNeu(a)},belegt:()=>false});
    if(!h){delete me.cl;return}me.cl.a=a;return clRein(k,h);
  }
  if(me.cl.a===0)return fenster14(n+_T(" sperren"),k,nkA(_T("Der Chat steht dann unter „Gesperrte Chats“ und öffnet sich mit deiner Chat-PIN.")),knopf16(_T("Chat sperren"),"nka16",()=>{fensterZu14();clRein(k)}),knopf16(_T("Abbrechen"),"nkz16",()=>fensterZu14()));
  const h=await clPinNeu(n+_T(" sperren"),k,_T("Neue PIN für diesen Chat"),_T("Chat sperren"),{vor:()=>{},belegt:clBelegt(k)});if(h)clRein(k,h);
}
async function clPinWechsel(k){
  const h=await clPinNeu(k?nm17(k):_T("Gesperrte Chats"),k,k?_T("Neue PIN für diesen Chat"):_T("Neue Chat-PIN"),_T("Speichern"),{vor:()=>{},belegt:k?clBelegt(k):()=>false});if(!h||!me.cl)return;
  if(k)me.cl={...me.cl,l:{...me.cl.l,[k]:h}};else me.cl={...me.cl,h};save();flushSave();done(_T("Chat-PIN geändert."));
}
async function clVergessen(){
  if(!await pwFrage(_T("Neue Chat-PIN festlegen?"),PWT17(),_T("Weiter")))return;if(!me.cl)return;
  if(me.cl.a===0)return clPinWechsel(null);
  fenster14(_T("Für welchen Chat?"),null,gruppe14(...clKeys17().map(k=>zeile14("",nm17(k),"",()=>{fensterZu14();clPinWechsel(k).catch(fail)},{av:k}))));
}
// Art wechseln: Erst wenn alle neuen PINs feststehen, wird umgestellt. Vorher abbrechen ändert nichts.
async function clArt(a){
  if(!me.cl||me.cl.a===a)return;
  if(!await pwFrage(_T("Einstellung ändern?"),PWT17(),_T("Weiter")))return;
  const ks=clKeys17(),l={};let h=null;
  if(a===0){h=await clPinNeu(_T("Eine PIN für alle"),null,_T("Neue Chat-PIN"),_T("Speichern"),{vor:()=>{},belegt:()=>false});if(!h)return;for(const k of ks)l[k]=1}
  else for(const k of ks){const x=await clPinNeu(nm17(k),k,_T("Neue PIN für diesen Chat"),_T("Speichern"),{vor:()=>{},belegt:y=>Object.values(l).includes(y)});if(!x)return done(_T("Nichts geändert."));l[k]=x}
  me.cl={a,s:me.cl.s,l,...(h?{h}:{})};clAuf.clear();save();flushSave();ui17();done(_T("Chat-PIN geändert."));
}
$("cl17").onclick=()=>{
  const n=clKeys17().length;
  if(!n)return fenster14(_T("Gesperrte Chats"),null,nkA(_T("Noch kein Chat ist gesperrt. Öffne einen Chat, tippe oben auf den Namen und dann auf „Chat sperren“.")),knopf16(_T("Fertig"),"nka16",()=>fensterZu14()));
  fenster14(_T("Gesperrte Chats"),null,artWahl17(me.cl.a,a=>{if(a===me.cl.a)return;fensterZu14();clArt(a).catch(fail)}),
    gruppe14(zeile14("key",_T("Chat-PIN ändern"),_T("Mit deinem App-Passwort"),()=>{fensterZu14();clVergessen().catch(fail)},{ohne:true})),knopf16(_T("Fertig"),"nkz16",()=>fensterZu14()));
};
$("cs17").onclick=()=>{
  const c=open;if(!c)return;const k=c.id;if(!clAn17(k))return clSperren(k).catch(fail);
  fenster14(_T("Chat-Schloss"),k,gruppe14(zeile14("key",_T("Chat-PIN ändern"),me.cl.a===0?_T("Gilt für alle gesperrten Chats"):_T("Gilt nur für diesen Chat"),async()=>{fensterZu14();if(await pwFrage(_T("Neue Chat-PIN festlegen?"),PWT17(),_T("Weiter")))clPinWechsel(me.cl.a===0?null:k).catch(fail)},{ohne:true}),
    zeile14("trash",_T("Sperre aufheben"),_T("Der Chat steht wieder in der Liste"),async()=>{fensterZu14();if(!await pwFrage(_T("Sperre aufheben?"),PWT17(),_T("Sperre aufheben"),k))return;clWeg17(k);flushSave();done(_T("Chat ist nicht mehr gesperrt."));if(open===c&&!$("info").hidden)fillInfo()},{rot:true,ohne:true})));
};
{const c0=chat;chat=async function(t){
  if(clAn17(t)&&!clAuf.has(t))await clFrage(t);
  wahlAus17();
  if(weg17(t)&&!(me.groups||{})[t]){me.weg={...me.weg};delete me.weg[t];save()}
  const r=await c0(t),c=open;
  if(c&&c.id===t){if(!clAn17(t))clAuf.clear();else if(me.cl.a===1)for(const x of [...clAuf])if(x!==t)clAuf.delete(x);if(clAn17(t))delete previews[t];fortNeu(c).catch(()=>{})}
  return r}}
{const h0=home;home=function(...a){if(homeF!=="lock")clAuf.clear();return h0.apply(this,a)};
 const t0=tab;tab=function(n){if(n!=="chats"&&homeF==="lock"){homeF="all";clAuf.clear();list()}return t0(n)};
 const e0=contactEntry;contactEntry=function(id){const e=e0(id);if(clAn17(id))for(const x of e.querySelectorAll(".last,.meta"))x.remove();return e}}
function clZeile17(q){
  const auf=homeF==="lock",ks=clKeys17(),z=$("lockrow");z.hidden=!ks.length||!!q&&!auf||homeF==="arch";z.classList.toggle("back",auf);
  z.querySelector("use").setAttribute("href",auf?"#i-back":"#i-lock");z.querySelector("span").textContent=auf?_T("Alle Chats"):_T("Gesperrte Chats");
  const neu=ks.filter(k=>((me.unread||{})[k]||0)>0).length;z.querySelector("em").textContent=auf?"":neu?neu+_T(" neu"):ks.length;
}
$("lockrow").onclick=async()=>{
  try{if(homeF==="lock"){homeF="all";clAuf.clear()}else{const k=await clFrage(null);if(k)return await chat(k);homeF="lock"}scrollTo(0,0);list()}catch(e){fail(e)}
};
// Verlässt man die App, gehen gesperrte Chats wieder zu, auch wenn die App selbst noch offen bleibt.
document.addEventListener("visibilitychange",()=>{if(!document.hidden||!priv||picking||!clAuf.size)return;clAuf.clear();homeF=homeF==="lock"?"all":homeF;if(!$("fen14").hidden)fensterZu14();if(open&&clAn17(open.id))home();else if(!open)list()});
// ---------- Kontakt auf Zeit ----------
const restZeit17=t=>{const m=t-Date.now();return m>864e5*1.02?(LANG==="en"?Math.ceil(m/864e5-.02)+" days left":"Noch "+Math.ceil(m/864e5-.02)+" Tage"):m>36e5?(LANG==="en"?Math.round(m/36e5)+" hrs left":"Noch "+Math.round(m/36e5)+" Std"):_T("Noch unter 1 Std")};
const endeIn17=n=>{const d=new Date();if(n===30)d.setMonth(d.getMonth()+1);else d.setDate(d.getDate()+n);return d.getTime()};
$("kz17").onclick=()=>{
  const c=open;if(!c||c.gid)return;const id=c.id,n=who(id),alt=(me.kzeit||{})[id];let neu=alt?alt.n:0;
  if((me.nk||[]).some(k=>k.id===id)||((me.hr||{}).l||{})[id])return fenster14(_T("Kontakt auf Zeit"),id,nkA(n+_T(" gehört zu deinem Notfallschutz und kann deshalb nicht automatisch gelöscht werden.")),knopf16(_T("Fertig"),"nka16",()=>fensterZu14()));
  const wann=x=>alt&&alt.n===x?alt.t:endeIn17(x),uhr=t=>new Date(t).toLocaleTimeString(LOC,{hour:"2-digit",minute:"2-digit"}),tag=t=>new Date(t).toLocaleDateString(LOC,{weekday:"long",day:"numeric",month:"long"});
  const z=(x,t,s)=>nkWahl(t,s,neu===x,()=>{neu=x});
  fenster14(_T("Kontakt auf Zeit"),id,nkA(_T("Danach werden Kontakt und Chat auf deinem Gerät gelöscht. ")+n+_T(" wird nicht benachrichtigt.")),
    gruppe14(z(0,_T("Aus"),_T("Der Kontakt bleibt gespeichert")),z(1,_T("1 Tag"),alt&&alt.n===1?_T("Bis ")+tag(alt.t)+", "+uhr(alt.t):_T("Bis morgen, ")+uhr(endeIn17(1))),z(7,_T("1 Woche"),_T("Bis ")+tag(wann(7))),z(30,_T("1 Monat"),_T("Bis ")+tag(wann(30)))),
    knopf16(_T("Speichern"),"nka16",()=>{fensterZu14();if(neu===(alt?alt.n:0))return;ohne17(id,["kzeit"]);if(neu)me.kzeit={...me.kzeit,[id]:{n:neu,t:endeIn17(neu)}};save();flushSave();done(neu?_T("Kontakt auf Zeit: ")+[...[[1,_T("1 Tag")],[7,_T("1 Woche")],[30,_T("1 Monat")]]].find(x=>x[0]===neu)[1]:_T("Der Kontakt bleibt gespeichert."));if(open===c){pqUi();if(!$("info").hidden)fillInfo()}}));
};
let kzL=0;
async function kzTick(){
  if(!me||!priv||kzL)return;const l=Object.entries(me.kzeit||{}).filter(([,x])=>x.t<=Date.now());if(!l.length)return;kzL=1;
  try{for(const [id] of l){if(!me.contacts[id]||weg17(id)){ohne17(id,["kzeit"]);save();continue}if((me.nk||[]).some(k=>k.id===id)||((me.hr||{}).l||{})[id])continue;const n=who(id);try{await kontaktWeg(id);done(n+_T(" wurde wie eingestellt gelöscht."))}catch(e){console.warn(e)}}}finally{kzL=0}
}
setInterval(()=>kzTick().catch(()=>{}),5000);
{const p0=pqUi;pqUi=function(){p0();const c=open,x=c&&!c.gid&&(me.kzeit||{})[c.id];if(!x||!c.keys)return;
  const s=$("peersub");s.textContent=canWrite(c,c.id)?_T("Ende-zu-Ende · ")+restZeit17(x.t):s.textContent.replace(_T("Ende-zu-Ende · "),"")+" · "+restZeit17(x.t)}}
{const w0=wahlKontakt16;wahlKontakt16=function(t,nicht,fn){return w0(t,[...nicht,...Object.keys(me.kzeit||{})],fn)}}
{const f0=fillInfo;fillInfo=function(){
  f0();const c=open;if(!c)return;const g=!!c.gid,p=!g&&!!(me.pending||{})[c.id],x=(me.kzeit||{})[c.id];
  $("kz17").hidden=g||p||isSup(c.id);$("kz17s").textContent=x?restZeit17(x.t):_T("Aus");$("cs17").hidden=p;$("cs17s").textContent=clAn17(c.id)?_T("An"):_T("Aus");$("kweg17").hidden=g||p;
  if(!g){const gs=Object.keys(me.groups||{}).filter(k=>me.groups[k].members.includes(c.id));[...$("common").children].forEach((b,i)=>{b.hidden=clAn17(gs[i])&&!clAuf.has(gs[i])});$("commonbox").hidden=!gs.some(k=>!clAn17(k)||clAuf.has(k))}
}}
// ---------- Höchster Schutz ----------
// Ein Schalter stellt mehrere Einstellungen streng ein und merkt sich die vorherigen. Was von selbst Daten löscht, bleibt eine eigene Entscheidung.
const HS17={lockAfter:"0",idleLock:"60",hideMsgs:true,preview:false,blockUnknown:true,readReceipts:false,typing:false,decoy:true,jitter:true};
const hsVoll=()=>Object.entries(HS17).every(([k,v])=>String(k==="idleLock"?me.idleLock||"0":setting(k)??false)===String(v));
function hsGilt(){save();flushSave();look();list();syncPicks();ruheT=performance.now();for(const x of document.querySelectorAll("[data-set]"))x.checked=setting(x.dataset.set);for(const x of document.querySelectorAll("[data-sel]"))x.value=setting(x.dataset.sel);syncPicks();ui17();if(open)gate()}
function hsSeite(){
  const d=neu14("div","me151"),Z=(i,t,s)=>zeile14(i,t,s),weiter=(i,t,w,f)=>zeile14(i,t,"",f,{w});
  d.append(gruppe14(schalt17("shield",_T("Höchster Schutz"),_T("Stellt alles unten auf einmal ein"),!!me.hs,async c=>{
      if(c.checked){const alt={};for(const k of Object.keys(HS17))alt[k]=me[k]===undefined?null:me[k];me.hs={alt};Object.assign(me,HS17);hsGilt();done(_T("Höchster Schutz ist an."))}
      else{if(!await pwFrage(_T("Höchsten Schutz ausschalten?"),PWT17(),_T("Ausschalten")))return hsSeite();for(const [k,v] of Object.entries((me.hs||{}).alt||{}))if(k in HS17){if(v===null)delete me[k];else me[k]=v}delete me.hs;hsGilt();done(_T("Höchster Schutz ist aus."))}
      hsSeite()})),
    ...(me.hs&&!hsVoll()?[nkA(_T("Du hast seitdem einzelne Einstellungen geändert. Zum Zurückstellen aus- und wieder einschalten."))]:[]),
    neu14("h2","",_T("Damit eingestellt")),gruppe14(Z("lock",_T("App sperrt sich sofort"),_T("Beim Verlassen und nach 1 Minute Inaktivität")),Z("eye",_T("Nachrichten verdeckt"),_T("Texte unscharf, keine Vorschau in der Liste")),Z("ban",_T("Unbekannte blockiert"),_T("Nur deine Kontakte erreichen dich")),Z("check",_T("Keine Lesebestätigungen"),_T("Auch „Schreibt gerade“ ist aus")),Z("shield",_T("Weniger Spuren am Server"),_T("Tarn-Nachrichten und zufällige Verzögerung"))),
    neu14("h2","",_T("Von dir einzurichten")),gruppe14(weiter("users",_T("Notfall-Kontakte"),$("nk16s").textContent,()=>{seiteWeg14();page("notfall");nkSeite()}),weiter("key",_T("Notfall-Code"),$("panicstate").textContent,()=>{seiteWeg14();page("notfall");$("panicbox").open=true;setTimeout(()=>zeigStelle($("panicbox")),300)}),weiter("lock",_T("Fehlversuche"),$("fp16s").textContent,()=>{seiteWeg14();page("notfall");fpSeite()})),
    nkA(_T("Beim Ausschalten gelten wieder deine vorherigen Einstellungen. Dafür ist dein Passwort nötig.")));
  seite14(_T("Höchster Schutz"),_T("Fertig"),seiteWeg14,null,d);
}
$("hs17").onclick=()=>hsSeite();
{const u0=ui17;ui17=function(){u0();if(!me)return;$("hs17s").textContent=me.hs?hsVoll()?_T("An"):_T("Angepasst"):_T("Aus");$("cl17s").textContent=!clKeys17().length?_T("Aus"):me.cl.a===0?_T("Eine PIN"):_T("Eigene PINs")};
 const e0=enter;enter=async function(...a){const r=await e0.apply(this,a);ui17();setTimeout(()=>kzTick().catch(()=>{}),300);return r}}
