// ---------- Version 1.5 ----------
// Kleine Zeichen und Zeilen in den Einstellungen
setTimeout(()=>{for(const b of document.querySelectorAll('[data-page] .row button.i')){let t=b.previousSibling;while(t&&t.nodeType===3&&!t.textContent.trim())t=t.previousSibling;if(!t||t.nodeType!==3)continue;
  // Das „i“ bleibt am letzten Wort und rutscht nie allein in die nächste Zeile.
  const v=t.textContent.trimEnd(),k=v.lastIndexOf(" ")+1,n=neu14("span","zs15"+(k?"":" solo15"));t.textContent=v.slice(0,k);n.append(v.slice(k));b.before(n);n.append(b)}},0);
{const z=(el,n)=>{const u=el&&el.querySelector(".ai use,.tile use,i use");if(u)u.setAttribute("href","#i-"+n)};
 z(document.querySelector("[data-sel=lockAfter]").closest(".row"),"timer");z($("qmode").closest(".row"),"lock");z($("panicbox"),"shield");
 const k=[...$("chat").children].find(x=>x.tagName==="HEADER")||$("chat").firstElementChild;k.append($("gedit14"));}
// Die Suche im Chat schließt sich beim Wechsel in einen anderen Chat.
{const c0=chat;chat=function(...a){if(!$("findbar").hidden)findClose();return c0.apply(this,a)}}
// Vorschau in der Chatliste: Linien-Zeichen nur bei echten Fotos, Sprachnachrichten usw., nie bei selbst getippten Emojis.
const VZ15=[["🎤","mic"],["📷","photo"],["👤","user"],["👁","eye"],["📊","poll"],["⏱","timer"],["🎬","film"],["📎","doc"]];
function pv15(r){
  const s=preview(r),z=(r.ttl||!isText(r)||pollOf(r.text))&&VZ15.find(([e])=>s.startsWith(e));if(!z)return [s];
  const i=neu14("i","vz15");i.innerHTML=icon(z[1]);return [i,s.slice(z[0].length).replace(/^\uFE0F?\s*/,"")];
}
// Falsches Passwort steht am Feld, falsche PIN über den Ziffern.
{const p=$("pin"),h=neu14("small"),q=neu14("p");h.id="falsch15";q.id="falschpin15";for(const e of [h,q]){e.hidden=true;e.setAttribute("role","alert")}
 $("unlock").querySelector(".main").before(h);$("pindots").after(q);
 new MutationObserver(()=>{const t=$("error").textContent;if(!t||$("lock").hidden)return;
  if(!$("unlock").hidden&&t===_T("Falsches Passwort.")){h.textContent=t;h.hidden=false;$("unlock").classList.add("falsch");$("error").textContent="";p.focus()}
  else if(!$("pinpad").hidden&&t===_T("Falsche PIN.")){q.textContent=t;q.hidden=false;$("error").textContent=""}}).observe($("error"),{childList:true});
 p.addEventListener("input",()=>{h.hidden=true;$("unlock").classList.remove("falsch")});$("pinkeys").addEventListener("click",()=>{q.hidden=true});}
// Selbstlöschen: Die Uhr steht unter dem Namen, damit der Name Platz hat.
{const p=$("peersub"),t=$("ttlbadge"),o={childList:true,characterData:true,subtree:true,attributes:true,attributeFilter:["hidden"]};
 const an=()=>{m.observe(p,o);m.observe(t,o)},m=new MutationObserver(()=>{
  const uhr=p.querySelector(".vz15"),gut=_T("Ende-zu-Ende")+" · "+_T("Geprüft");
  if(uhr&&t.hidden&&!$("chat").classList.contains("infomode")){m.disconnect();p.textContent=gut;an();return}
  const zeig=!t.hidden&&(uhr||p.textContent===gut);t.classList.toggle("weg15",!!zeig);if(!zeig)return;
  const z=t.querySelector("span").textContent;if(p.dataset.z===z&&uhr)return;
  m.disconnect();const i=neu14("i","vz15");i.innerHTML=icon("timer");p.replaceChildren(_T("Ende-zu-Ende")+" · ",i,z);p.dataset.z=z;an()});an();}
// Leere Seiten überall gleich
function leer15(el,ic,a,b){el.classList.add("leer15");const i=neu14("i");i.innerHTML=icon(ic);el.replaceChildren(i,neu14("b","tt14",a),neu14("span","",b))}
leer15($("nocontacts"),"users",_T("Noch keine Kontakte"),_T("Tippe oben auf + und gib die ID ein oder scanne den QR-Code."));
leer15($("nohits2"),"search",_T("Nichts gefunden"),_T("Versuch es mit einem anderen Wort."));
{const s=seite14;seite14=function(titel,knopf,...a){s(titel,knopf,...a);$("s14go").hidden=!knopf;$("s14go").disabled=false}}
{const z=zurueck14;zurueck14=function(){
  if(!$("viewer").hidden)return false;
  if($("fen14").hidden&&$("seite14").hidden&&!$("chat").hidden&&!$("findbar").hidden){findClose();return true}
  return z()}}

// ---------- Dateien ----------
// Eine Datei reist wie ein Video: verschlüsselt, in Teilen, jeder Teil mit eigenem Schlüssel. Der Server sieht weder Name noch Art.
const datMax=c=>c.gid?Math.max(4,Math.min(FMAX,Math.floor(60/Math.max(1,c.peers.length)))):FMAX;
const datEnd=n=>{const m=/\.([A-Za-z0-9]{1,8})$/.exec(n);return m?m[1].toLowerCase():""};
// Nur der letzte Teil des Namens, ohne unsichtbare Zeichen und ohne Zeichen, die die Leserichtung umdrehen.
function datName(n){
  let s=String(n||"").split(/[\\/]/).pop().replace(/[\u0000-\u001f\u007f-\u009f\u00ad\u061c\u200b-\u200f\u2028-\u202e\u2060-\u206f\ufeff]/g,"").replace(/[<>:"|?*]/g,"_").replace(/^[.\s]+|[.\s]+$/g,"");
  if(s.length>80){const e=datEnd(s);s=[...s].slice(0,78-e.length).join("").slice(0,79-e.length)+(e?"."+e:"")}
  return s||_T("Datei");
}
function datMeta(x){return x&&typeof x.n==="string"&&x.n.length<=200&&Number.isInteger(x.s)&&x.s>0&&x.s<=FMAX*VPART&&typeof x.x==="string"&&/^[A-Za-z0-9+\/]{43}=$/.test(x.x)?{n:datName(x.n),s:x.s,x:x.x}:null}
const datInfo=r=>{try{return datMeta(JSON.parse(r.text.slice(DATEI.length)))}catch{return null}};
const gross15=n=>n<1000?n+_T(" Bytes"):n<1e6?Math.max(1,Math.round(n/1000))+" KB":(n/1e6).toLocaleString(LOC,{maximumFractionDigits:1})+" MB";
const datSub=m=>{const e=datEnd(m.n);return (e?e.toUpperCase()+" · ":"")+gross15(m.s)};
const DATMIME={pdf:"application/pdf",jpg:"image/jpeg",jpeg:"image/jpeg",png:"image/png",gif:"image/gif",webp:"image/webp",heic:"image/heic",txt:"text/plain",csv:"text/csv",doc:"application/msword",docx:"application/vnd.openxmlformats-officedocument.wordprocessingml.document",xls:"application/vnd.ms-excel",xlsx:"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",ppt:"application/vnd.ms-powerpoint",pptx:"application/vnd.openxmlformats-officedocument.presentationml.presentation",zip:"application/zip",epub:"application/epub+zip",mp3:"audio/mpeg",m4a:"audio/mp4",wav:"audio/wav",mp4:"video/mp4",mov:"video/quicktime"};
const DATBOES=new Set("exe apk apks xapk msi bat cmd com scr js jse mjs vbs vbe wsf hta jar ps1 sh command lnk url iso img dmg pkg deb rpm reg html htm xhtml mht svg xml docm xlsm pptm dll app ipa mobileconfig".split(" "));
let datNow=null;
$("pmdat").onclick=()=>{$("plusmenu").hidden=true;picking=Date.now();$("dfile").click()};
$("dfile").addEventListener("cancel",()=>{picking=0});
$("dfile").onchange=()=>{
  $("error").textContent="";const f=$("dfile").files[0],c=open;picking=0;$("dfile").value="";if(!f||!c)return;
  const max=Math.floor(datMax(c)*VPART*3/4);
  if(!f.size)return fail(new Error(_T("Diese Datei ist leer.")));
  if(f.size>max)return fail(new Error(_T("Die Datei ist zu groß. Hier gehen höchstens ")+gross15(max)+"."));
  const echt=datName(f.name),e=datEnd(echt),neutral=_T("Datei")+(e?"."+e:""),n=datNow={c,f,name:echt};
  const kopf=zeile14("doc",echt,datSub({n:echt,s:f.size}),null),lab=neu14("label","z14"),i=neu14("i"),x=neu14("span","",_T("Dateiname verbergen")),sm=neu14("small","",_T("Kommt an als: ")+neutral),sw=neu14("input");
  i.innerHTML=icon("eyeoff");x.append(sm);sw.type="checkbox";sw.setAttribute("role","switch");lab.append(i,x,sw);
  sw.onchange=()=>{n.name=sw.checked?neutral:echt;kopf.querySelector("span").firstChild.textContent=n.name};
  const bild=/^image\//.test(f.type),t=neu14("p","still14 dath",bild?_T("Als Datei bleibt das Bild unverändert. Ort und Kamera können darin stehen. Über „Foto“ werden sie entfernt."):_T("Die Datei kommt unverändert an. Darin kann stehen, wer sie erstellt hat."));
  const go=neu14("button","kn14",_T("Senden"));go.type="button";go.onclick=()=>{fensterZu14();datNow=null;datSend(n).catch(fail)};
  fenster14(_T("Datei senden"),null,gruppe14(kopf,lab),t,...(Number($("ttl").value)?[neu14("p","still14 dath",_T("Selbstlöschen gilt nur für den Chat. Eine gespeicherte Datei bleibt."))]:[]),go);
};
async function datSend(n){
  const u=new Uint8Array(await n.f.arrayBuffer().catch(()=>{throw new Error(_T("Die Datei lässt sich nicht lesen."))}));let bin="";for(let i=0;i<u.length;i+=8192)bin+=String.fromCharCode(...u.subarray(i,i+8192));
  const data=btoa(bin),m=datMeta({n:n.name,s:u.length,x:await sha64(data)});if(!m)throw new Error(_T("Die Datei lässt sich nicht lesen."));
  await post(n.c,FTXT,{vid:{meta:DATEI+JSON.stringify(m),data}});n.c.gid||markChat(n.c.id);
}
function datEl(rec){
  const m=datInfo(rec),b=neu14("button","datb"),i=neu14("i"),t=neu14("span","",m?m.n:_T("Datei")),s=neu14("small","vdur",vprog[rec.mid]||(m?datSub(m):""));
  b.type="button";i.innerHTML=icon("doc");t.append(s);b.append(i,t);b.onclick=e=>{e.stopPropagation();if(!selected)datOpen(rec).catch(fail)};return b;
}
async function datOpen(rec){
  const m=datInfo(rec),d=m&&await bigGet("v",rec.mid);if(!d)throw new Error(_T("Die Datei ist nicht mehr auf diesem Gerät."));
  const raw=atob(d),u=new Uint8Array(raw.length);for(let i=0;i<raw.length;i++)u[i]=raw.charCodeAt(i);const e=datEnd(m.n);
  await saveOut(new Blob([u],{type:DATMIME[e]||"application/octet-stream"}),m.n,e,m.n,rec.mine?"":DATBOES.has(e)?_T("Vorsicht: Diese Art Datei kann deinem Gerät schaden. Speichere sie nur, wenn du sie wirklich erwartest. "):_T("Öffne nur Dateien, die du erwartest. "));
}

// ---------- Alles aus dem Chat ----------
const LINK15=/https?:\/\/[^\s<>"'„“”]+/gi;
async function alles15(c){
  const l=[];
  for(const r of (await chatMsgs(c.id)).reverse()){
    if(picOk(r))l.push({a:"foto",r});else if(isVid(r))l.push({a:"video",r});else if(isDat(r))l.push({a:"datei",r});
    else if(isText(r))for(const x of r.text.match(LINK15)||[]){let k=x.length;while(k>0&&".,;:!?)]}".includes(x[k-1]))k--;const u=x.slice(0,k);try{if(new URL(u).host&&u.length<=2000&&!/[\u200e\u200f\u202a-\u202e\u2066-\u2069]/.test(u))l.push({a:"link",r,u})}catch{}}
  }
  return l;
}
const A15=[["foto",_T("Fotos"),"photo"],["video",_T("Videos"),"film"],["datei",_T("Dateien"),"doc"],["link",_T("Links"),"link"]];
const foto15=r=>{const i=neu14("img");i.alt=_T("Foto");i.src=r.text.slice(PHOTO.length);i.onclick=()=>galOpen(r).catch(fail);return i};
fillMedia=async function(c){
  const l=await alles15(c);if(open!==c)return;const f=l.filter(x=>x.a==="foto"),n=A15.map(([k,t])=>[l.filter(x=>x.a===k).length,t]).filter(([z])=>z);
  $("mediabox").hidden=!l.length;$("media").hidden=!f.length;$("media").replaceChildren(...f.slice(0,4).map(x=>foto15(x.r)));
  $("mediaz15").replaceChildren(zeile14("grid",_T("Alles ansehen"),n.map(([z,t])=>z+" "+(z===1?EINS15[t]||t:t)).join(", "),()=>seiteAlles15(c).catch(fail)));
};
const EINS15={[_T("Fotos")]:_T("Foto"),[_T("Videos")]:_T("Video"),[_T("Dateien")]:_T("Datei"),[_T("Links")]:_T("Link")};
let art15="";
async function seiteAlles15(c){
  const l=await alles15(c);if(open!==c)return;
  const seg=neu14("div","segs seg15a"),box=neu14("div","alles15"),da=k=>l.some(x=>x.a===k);if(!da(art15))art15=(A15.find(([k])=>da(k))||A15[0])[0];
  const zeig=()=>{
    for(const b of seg.children){b.classList.toggle("on",b.dataset.a===art15);b.setAttribute("aria-pressed",String(b.dataset.a===art15))}
    const m=l.filter(x=>x.a===art15),out=[];let mon="",g=null;
    if(!m.length){const e=neu14("div"),[,t,ic]=A15.find(([k])=>k===art15);leer15(e,ic,t,_T("In diesem Chat ist noch nichts davon."));return box.replaceChildren(e)}
    for(const x of m){
      const d=new Date(atOf(x.r)),k=d.toLocaleDateString(LOC,{month:"long",year:"numeric"}),wann=(x.r.mine?_T("Du"):who(x.r.peer))+" · "+d.toLocaleDateString(LOC,{day:"2-digit",month:"2-digit"});
      if(k!==mon){mon=k;g=neu14("div",art15==="foto"||art15==="video"?"raster15":"g14");out.push(neu14("h2","",k),g)}
      if(x.a==="foto")g.append(foto15(x.r));
      else if(x.a==="video"){const b=neu14("button");b.type="button";b.append(...vidEl(x.r));b.onclick=()=>vidOpen(x.r).catch(fail);g.append(b)}
      else if(x.a==="datei"){const q=datInfo(x.r);if(q)g.append(zeile14("doc",q.n,datSub(q)+" · "+wann,()=>datOpen(x.r).catch(fail),{ohne:true}))}
      else{const u=new URL(x.u);g.append(zeile14("link",u.host,(u.pathname+u.search).length>1?(u.pathname+u.search).slice(0,60)+" · "+wann:wann,()=>openLink(x.u).catch(fail),{ohne:true}))}
    }
    box.replaceChildren(...out);$("s14in").scrollTop=0;
  };
  seg.append(...A15.map(([k,t])=>{const b=neu14("button","",t);b.type="button";b.dataset.a=k;b.onclick=()=>{art15=k;zeig()};return b}));
  seite14(_T("Alles aus dem Chat"),"",null,null,seg,box);zeig();
}
{const j=jumpTo;jumpTo=function(...x){if(!$("seite14").hidden)seiteWeg14();return j(...x)}}
// „Mehr“ in der Foto- und Video-Ansicht führt zur Nachricht im Chat.
{const m=menuOf;menuOf=function(mid){if(!$("seite14").hidden)seiteWeg14();if(!$("info").hidden)info(false);setTimeout(()=>m(mid),60)}}

// ---------- Rückgängig ----------
// Gelöscht wird sofort. Fünf Sekunden lang bleiben die verschlüsselten Einträge im Arbeitsspeicher, dann sind auch sie weg.
// Wird die App vorher gesperrt oder beendet, ist nichts mehr da.
const UNDO15=5000;let undo15=null;
async function weg15(recs,text,zurueck){
  const ks=[],bs=[],rows=[],big=[],hol=async(st,k,z)=>k.length?tx(st,"readonly",o=>{for(const x of k){const q=o.get(x);q.onsuccess=()=>{if(q.result)z.push(q.result)}}}):null;
  const aus=new Map();for(const r of recs){const k=await tag("m",r.mid);ks.push(k);aus.set(k,r);if(isVid(r)||isDat(r))bs.push(await tag("v",r.mid))}
  await hol("msgs",ks,rows);await hol("out",bs,big).catch(()=>{});
  await delMsgs(recs.map(r=>r.mid));undoZu15();
  const alt=$("undo15"),b=alt.querySelector("button");alt.querySelector("span").textContent=text;alt.hidden=false;alt.classList.remove("lauf15");void alt.offsetWidth;alt.classList.add("lauf15");
  const u=undo15={t:setTimeout(undoZu15,UNDO15)};
  b.onclick=async()=>{
    if(undo15!==u)return;undoZu15();
    try{const jetzt=Date.now(),da=rows.filter(r=>{const x=aus.get(r.mid);return !(x&&x.end&&x.end<=jetzt)});
      await tx("msgs","readwrite",o=>{for(const r of da)o.put(r)});if(big.length)await tx("out","readwrite",o=>{for(const r of big)o.put(r)});
      await zurueck();done(_T("Wieder da."));
    }catch(e){fail(e)}
  };
}
function undoZu15(){if(undo15)clearTimeout(undo15.t);undo15=null;const e=$("undo15");e.hidden=true;e.querySelector("button").onclick=null}
async function msgWeg15(c,rec){
  await weg15([rec],_T("Nachricht gelöscht"),async()=>{await refreshLast(c.id);if(open===c)await render(c)});dropBubble(rec.mid);await refreshLast(c.id);
}
const chatWeg15=async(key,group)=>{
  const vor={chats:(me.chats||{})[key],unread:(me.unread||{})[key],arch:(me.arch||{})[key],draft:(me.drafts||{})[key]};
  await weg15(await chatMsgs(key),group?_T("Chat geleert"):_T("Chat gelöscht"),async()=>{
    if(vor.chats)me.chats={...me.chats,[key]:true};if(vor.arch)me.arch={...me.arch,[key]:true};if(vor.draft)draft(key,vor.draft);me.unread={...me.unread,[key]:vor.unread||0};save();
    await refreshLast(key);if(open&&open.id===key)await render(open);else if(!open)list();
  });
  delete lastInfo[key];delete previews[key];draft(key,"");me.unread={...me.unread,[key]:0};
};
async function zeileWeg15(wrap){
  if(setting("calm")||matchMedia("(prefers-reduced-motion:reduce)").matches||!wrap.animate)return;
  wrap.style.overflow="hidden";await wrap.animate([{height:wrap.offsetHeight+"px",opacity:1},{height:"0px",opacity:0}],{duration:260,easing:"cubic-bezier(.2,.9,.25,1)",fill:"forwards"}).finished.catch(()=>{});
}
