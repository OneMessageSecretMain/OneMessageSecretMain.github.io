// ---------- Feinschliff überall (Version 1.4) ----------
const neu14=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e};
// Eine Zeile mit Zeichen oder Profilbild, Text, Wert rechts.
function zeile14(ico,t,s,fn,o={}){
  const b=neu14(fn?"button":"div","z14"+(o.rot?" rot":""));if(fn){b.type="button";b.onclick=fn}
  if(o.av){const a=neu14("span","avatar");paint(a,o.av);b.append(a)}else{const i=neu14("i");i.innerHTML=icon(ico);b.append(i)}
  const x=neu14("span","",t);if(s)x.append(neu14("small","",s));b.append(x);
  if(o.w)b.append(neu14("em",o.wc||"",o.w));
  if(fn&&!o.ohne)b.insertAdjacentHTML("beforeend",'<svg class="ic nx" aria-hidden="true"><use href="#i-next"/></svg>');
  return b;
}
const gruppe14=(...z)=>{const g=neu14("div","g14");g.append(...z);return g};
// ---------- Fenster von unten und ganze Seite ----------
let seiteZu14=null;
function fenster14(titel,av,...inhalt){
  const k=neu14("div","fkopf"),b=neu14("b","tt14",titel);if(av){const a=neu14("span","avatar");paint(a,av);k.append(a)}k.append(b);
  $("fen14").setAttribute("aria-label",titel);document.querySelector("#fen14 .fbox").replaceChildren(k,...inhalt);$("fen14").hidden=false;
}
function fensterZu14(){$("fen14").hidden=true;document.querySelector("#fen14 .fbox").replaceChildren()}
$("fen14").onclick=e=>{if(e.target===$("fen14"))fensterZu14()};
function seite14(titel,knopf,go,zurueck,...inhalt){
  $("s14t").textContent=titel;$("seite14").setAttribute("aria-label",titel||knopf);$("s14in").replaceChildren(...inhalt);$("s14in").scrollTop=0;
  $("s14go").textContent=knopf;$("s14go").onclick=go;seiteZu14=zurueck||null;$("seite14").hidden=false;
}
function seiteWeg14(){$("seite14").hidden=true;$("s14in").replaceChildren();seiteZu14=null}
$("s14back").onclick=()=>seiteZu14?seiteZu14():seiteWeg14();
// Schließt das oberste Fenster dieser Version. Für Escape und die Zurück-Taste der Android-App.
function zurueck14(){
  if(!$("fen14").hidden){fensterZu14();return true}
  if(!$("seite14").hidden){$("s14back").click();return true}
  if(!$("moveinbox").hidden){$("mvno").click();return true}
  if(!$("setup").hidden){$("suback").click();return true}
  return false;
}
addEventListener("keydown",e=>{if(e.key==="Escape"&&$("confirm").hidden&&$("cardpick").hidden)zurueck14()});
// Wischen vom Rand gehört hier nicht dem Chat darunter.
for(const id of ["fen14","seite14"])for(const n of ["pointerdown","pointermove","pointerup","touchstart","touchmove","touchend"])$(id).addEventListener(n,e=>e.stopPropagation(),{passive:true});
// ---------- Profilbilder ohne Foto ----------
function bu14(a,name){a.replaceChildren(neu14("i","bu14",([...name.trim()][0]||"?").toUpperCase()))}
function grav14(a,key,g){
  const pic=id=>setting("showPics")&&((me.profiles||{})[id]||{}).p,ids=g.members.filter(x=>x!==me.id).sort((x,y)=>(pic(y)?1:0)-(pic(x)?1:0)).slice(0,2);
  if(ids.length<2){a.innerHTML=icon("users");return}
  a.classList.add("dop14");a.replaceChildren(...ids.map(id=>{const s=neu14("span","avatar");paint(s,id);return s}));
}
{const l=lookPrev;lookPrev=function(){l();if($("lpav").textContent==="LE")bu14($("lpav"),"Lena")}}
{const s=showProfile;showProfile=function(){s();$("mesi").hidden=!!me.bk}}
// ---------- Kontakt teilen, Weiterleiten, Auswahl ----------
function cpAuf14(art){
  const rows=[...$("cplist").querySelectorAll(".mrow")];$("cpq").hidden=!art||rows.length<7;$("cpqi").value="";
  if(art===2){// IDs nur zeigen, wenn zwei Kontakte gleich heißen
    const n={},name=r=>r.children[1].firstChild.textContent;for(const r of rows)n[name(r)]=(n[name(r)]||0)+1;
    for(const r of rows){const s=r.querySelector("small");if(s&&/^[A-Z0-9]{8}$/.test(s.textContent))s.hidden=n[name(r)]<2}
  }
  $("cardpick").hidden=false;
}
$("cpqi").oninput=()=>{const q=norm($("cpqi").value.trim());for(const r of $("cplist").querySelectorAll(".mrow"))r.hidden=!!q&&!norm(r.textContent).includes(q)};
// ---------- Personen auswählen ----------
// o: titel, knopf, ids, max, fest (Zeilen darüber), sperre(id) => Grund, fertig(ids)
function wahl14(o){
  const sel=o.sel||[],oben=neu14("div","wah14"),such=neu14("label","search"),qi=neu14("input"),liste=neu14("div","g14");
  such.innerHTML=icon("search");qi.type="search";qi.placeholder=_T("Suchen");qi.autocomplete="off";such.append(qi);
  const kurz=id=>who(id).split(" ")[0];
  const zeig=()=>{
    oben.hidden=!sel.length;oben.replaceChildren(...sel.map(id=>{const b=neu14("button"),a=neu14("span","avatar"),x=neu14("b");b.type="button";paint(a,id);x.innerHTML=icon("x");b.append(a,x,neu14("span","",kurz(id)));b.setAttribute("aria-label",who(id)+_T(" entfernen"));b.onclick=()=>{sel.splice(sel.indexOf(id),1);zeig()};return b}));
    for(const b of liste.children)b.setAttribute("aria-pressed",String(sel.includes(b.dataset.id)));
    $("s14go").disabled=!sel.length;
  };
  liste.append(...o.ids.map(id=>{
    const grund=o.sperre&&o.sperre(id),b=zeile14("",who(id),grund||"",()=>{
      if(grund)return toast(_T("Prüft oder bestätigt euch zuerst mit: ")+who(id));
      if(sel.includes(id))sel.splice(sel.indexOf(id),1);else if(sel.length>=o.max)return toast(_T("Höchstens 15 Personen pro Gruppe."));else sel.push(id);zeig()},{av:id,ohne:true});
    const c=neu14("span","ck14");c.innerHTML=icon("check");b.dataset.id=id;if(grund)b.setAttribute("aria-disabled","true");b.append(c);return b;
  }));
  qi.oninput=()=>{const q=norm(qi.value.trim());for(const b of liste.children)b.hidden=!!q&&!norm(who(b.dataset.id)).includes(q)};
  such.hidden=o.ids.length<7;liste.hidden=!o.ids.length;
  const nix=neu14("p","still14",_T("Keine weiteren Kontakte."));nix.hidden=!!o.ids.length;
  seite14(o.titel,o.knopf,()=>o.fertig(sel),o.zurueck,...(o.fest||[]),oben,such,liste,nix);zeig();
}
var gpic14=null;
function bildKnopf14(ico,label,fn){const b=neu14("button","bild14");b.type="button";b.setAttribute("aria-label",label);b.innerHTML=icon(ico)+"<b>"+icon("photo")+"</b>";b.onclick=fn;return b}
const bildZeig14=(b,p)=>{const i=neu14("img");i.alt="";i.src=p;b.firstElementChild.replaceWith(i)};
function neueGruppe14(sel=[]){
  if(!$("addsheet").hidden)closeAdd();gpic14=null;
  const ids=[...document.querySelectorAll("#gpick input")].map(x=>x.value);
  wahl14({titel:_T("Neue Gruppe"),knopf:_T("Weiter"),ids,max:14,sel,sperre:id=>trustLoose(id)?"":_T("Noch nicht geprüft"),fertig:s=>{
    const n=neu14("input","feld14"),t=neu14("h1","tt14 gross14",_T("Wie heißt die Gruppe?")),datei=neu14("input");n.maxLength=30;n.placeholder=_T("Name der Gruppe");n.autocomplete="off";n.value=$("gname").value;n.enterKeyHint="done";
    datei.type="file";datei.accept="image/*";datei.hidden=true;
    const bild=bildKnopf14("users",_T("Gruppenbild wählen"),()=>{picking=Date.now();datei.click()});
    datei.addEventListener("cancel",()=>{picking=0});
    datei.onchange=async()=>{picking=0;const f=datei.files[0];if(!f)return;try{gpic14=await avatarPhoto(f);bildZeig14(bild,gpic14)}catch(err){fail(err)}};
    const go=()=>{const name=n.value.trim();if(!name)return n.focus();$("gname").value=name;for(const x of document.querySelectorAll("#gpick input"))x.checked=s.includes(x.value);seiteWeg14();$("group").requestSubmit()};
    seite14("",_T("Gruppe erstellen"),go,()=>{$("gname").value="";neueGruppe14(s)},t,bild,n,neu14("p","still14",_T("Mit ")+s.map(who).join(", ")),datei);
    n.oninput=()=>{$("s14go").disabled=!n.value.trim()};n.onkeydown=e=>{if(e.key==="Enter"){e.preventDefault();go()}};n.oninput();
  }});
}
{const o=openAdd;openAdd=function(w){if(w==="group")return neueGruppe14();o(w)}}
$("asgroup").onclick=()=>neueGruppe14();
$("ecshare").onclick=()=>$("myshare").click();
// ---------- Gruppe: Mitglieder stehen nur noch einmal da ----------
function mitglieder14(){
  const c=open,g=c&&c.gid&&me.groups[c.gid];$("gedit14").hidden=!g||!isAdm(g,me.id);if(!g)return;
  const admin=isAdm(g,me.id);$("gcount").textContent=g.members.length+_T(" Mitglieder");$("infoid").hidden=true;
  $("gview").replaceChildren(...(admin?[zeile14("userplus",_T("Hinzufügen oder einladen"),"",dazu14)]:[]),...g.members.map((id,i)=>
    zeile14("",id===me.id?_T("Du"):who(id),"",id===me.id?null:()=>mitglied14(id),{av:id,ohne:true,w:i===0?_T("Ersteller"):isAdm(g,id)?_T("Admin"):""})));
}
{const f=fillInfo;fillInfo=function(){f();mitglieder14()}}
const haken14=(id,an)=>{const x=[...document.querySelectorAll("#gmembers input")].find(y=>y.value===id);if(x)x.checked=an};
function mitglied14(id){
  const c=open,g=me.groups[c.gid],boss=g.members[0]===me.id,adm=isAdm(g,id),zu=f=>()=>{fensterZu14();f()};
  const a=[zeile14("chat",_T("Nachricht"),"",zu(()=>chat(id).catch(fail))),zeile14("user",_T("Profil ansehen"),"",zu(()=>chat(id).then(()=>info(true)).catch(fail)))];
  if(boss)a.push(zeile14("shield",adm?_T("Admin-Rechte entziehen"):_T("Zum Admin machen"),adm?"":_T("Darf Mitglieder, Bild und Text ändern"),zu(()=>setAdmin(id,!adm).catch(fail))));
  const b=isAdm(g,me.id)&&id!==g.members[0]&&(boss||!adm)?[gruppe14(zeile14("exit",_T("Aus der Gruppe entfernen"),"",zu(async()=>{
    if(!await confirmBox({title:who(id)+_T(" entfernen?"),text:_T("Neue Nachrichten der Gruppe bekommt diese Person dann nicht mehr. Alte bleiben auf ihrem Handy."),ok:_T("Entfernen")})||open!==c)return;
    haken14(id,false);$("gsave").click()}),{rot:true,ohne:true}))]:[];
  fenster14(who(id),id,gruppe14(...a),...b);
}
function dazu14(){
  const c=open,g=me.groups[c.gid],ids=[...document.querySelectorAll("#gmembers input")].filter(x=>!x.checked).map(x=>x.value).filter(id=>me.contacts[id]);
  const link=!$("ginvite").hidden&&!$("ginvite").parentElement.hidden,fest=link?[gruppe14(zeile14("qr",_T("Per Link oder QR-Code einladen"),_T("Wer ihn öffnet, schickt dir eine Anfrage"),()=>{seiteWeg14();$("ginvite").click()}),...($("ginvreset").hidden?[]:[zeile14("link",_T("Einladungslink zurücksetzen"),_T("Der alte Link geht dann nicht mehr"),()=>{seiteWeg14();$("ginvreset").click()})]))]:[];
  wahl14({titel:_T("Hinzufügen"),knopf:_T("Hinzufügen"),ids,max:15-g.members.length,fest,sperre:id=>trustLoose(id)?"":_T("Noch nicht geprüft"),fertig:s=>{seiteWeg14();if(open!==c)return;for(const id of s)haken14(id,true);$("gsave").click()}});
}
$("gedit14").onclick=()=>{
  const c=open,g=c&&c.gid&&me.groups[c.gid];if(!g)return;const t=neu14("textarea"),ok=neu14("button","kn14",_T("Speichern"));t.maxLength=200;t.placeholder=_T("Worum geht es in der Gruppe?");t.value=g.d||"";ok.type="button";
  ok.onclick=()=>{fensterZu14();if(open!==c||t.value.trim()===(g.d||""))return;$("gdescin").value=t.value;$("gdescsave").click()};
  fenster14(g.name,c.gid,gruppe14(zeile14("photo",_T("Gruppenbild ändern"),"",()=>{fensterZu14();picking=Date.now();$("gpicfile").click()})),t,ok);
};
// ---------- Neuer Kontakt: zwei klare Wege ----------
function erst14(){
  const c=open,e=$("erst14"),leer=$("chatempty");if(!c||!c.keys){e.hidden=true;return}
  const k=!c.gid&&c.keys[c.id],inInfo=!$("info").hidden,ohne=!c.bubbles.size;
  const neu=!!k&&!isSup(c.id)&&!isSup(me.id)&&!(me.pending||{})[c.id]&&!(me.blocked||{})[c.id]&&!canWrite(c,c.id)&&!checked(c,c.id)&&!tMine(c,c.id)&&!tMoved(c,c.id);
  e.hidden=inInfo||!ohne||!neu;
  if(!e.hidden){
    $("firstbar").hidden=$("vbar").hidden=leer.hidden=true;$("text").placeholder=_T("Kurz Hallo sagen");
    paint($("erstav"),c.id);$("erstn").textContent=who(c.id);$("ersttofu").hidden=$("vtofu").hidden;
    $("erst1").textContent=firstOk(c,c.id)?_T("Bis dahin geht genau eine Nachricht. Schreib nichts Vertrauliches."):_T("Danach könnt ihr frei schreiben.");
  }
  // Leerer Chat nach der gegenseitigen Prüfung: „Ihr seid verbunden“. Nur, wenn wirklich beide geprüft haben.
  const ja=!!k&&!isSup(c.id)&&both(c,c.id),art=ja?c.id:"";
  if((leer.dataset.k||"")!==art){leer.dataset.k=art;leer.classList.toggle("paar14",ja);
    if(ja){const p=neu14("div","paar"),h=neu14("b");for(const id of [me.id,c.id]){const a=neu14("span","avatar");paint(a,id);p.append(a)}h.innerHTML=icon("check");p.append(h);
      leer.replaceChildren(p,neu14("b","tt14",_T("Ihr seid verbunden")),neu14("span","",who(c.id)+_T(" und du habt euch gegenseitig geprüft. Ab jetzt könnt ihr frei schreiben.")))}
    else{leer.innerHTML=icon("lock");leer.append(neu14("b","",_T("Noch keine Nachrichten")),neu14("span","",_T("Alles, was ihr hier schreibt, ist Ende-zu-Ende verschlüsselt.")))}}
}
{const g=gate;gate=function(){g();erst14()};const r=render;render=async function(c){await r(c);if(open===c)erst14()}}
const hin14=()=>{info(true);toSafety()};
$("erstja").onclick=()=>{const c=open,go=id=>()=>{if(open!==c)return;hin14();$(id).click()};choose(_T("Ihr seid zusammen"),_T("Einer zeigt seinen QR-Code, der andere scannt."),[[_T("Ich zeige meinen QR-Code"),go("vqrshow")],[_T("Ich scanne den QR-Code"),go("vqrscan")]])};
$("erstnein").onclick=hin14;
$("ersttofu").onclick=()=>$("vtofu").click();
// ---------- Nachrichten ----------
// „Einmal-Foto · noch nicht geöffnet“ in zwei Zeilen.
function once14(sp,t){const [a,b]=t.split(" · ");sp.replaceChildren(a);if(b)sp.append(neu14("em","",b.charAt(0).toUpperCase()+b.slice(1)))}
// Link: Die Webseite steht fett da, damit man sieht, wohin er führt. Vor dem Öffnen zeigt die App weiter die ganze Adresse.
function link14(a,u,url){
  const o=url.protocol+"//"+url.host;a.setAttribute("aria-label",u);
  if(url.username||url.password||!u.toLowerCase().startsWith(o)){a.textContent=u;return}
  const rest=u.slice(o.length);if(url.protocol!=="https:")a.append(neu14("span","",url.protocol+"//"));a.append(neu14("b","",url.host));if(rest&&rest!=="/")a.append(neu14("span","",rest));
}
// ---------- Aufnahme: Tonwelle ----------
let ton14=null;
function welle14(on){
  if(ton14){clearInterval(ton14.iv);ton14.ac.close().catch(()=>{});ton14=null}
  const w=$("recw");w.replaceChildren();$("recbar").classList.remove("knapp14");if(!on||!recNow)return;const R=recNow;
  try{
    const ac=new (window.AudioContext||window.webkitAudioContext)(),an=ac.createAnalyser();an.fftSize=512;ac.createMediaStreamSource(R.stream).connect(an);const d=new Uint8Array(an.fftSize);
    ton14={ac,iv:setInterval(()=>{
      if(recNow!==R)return welle14(false);if((Date.now()-R.t0)/1000>REC_MAX-10)$("recbar").classList.add("knapp14");if(R.rec.state==="inactive")return;
      an.getByteTimeDomainData(d);let m=0;for(const v of d)m=Math.max(m,Math.abs(v-128));const u=neu14("u");u.style.height=Math.round(4+Math.min(1,Math.sqrt(m/90))*24)+"px";w.append(u);if(w.children.length>60)w.firstChild.remove();
    },90)};
  }catch{}
}
{const r=recUi;recUi=function(on){r(on);welle14(on)}}
$("ppone").addEventListener("change",()=>{if($("ppone").checked)toast(_T("Nach dem Öffnen gelöscht, auch bei dir."))});
// ---------- Suche: Filter weg, solange gesucht wird ----------
$("q").addEventListener("input",()=>document.querySelector("[data-tab=chats]").classList.toggle("sucht14",!!$("q").value.trim()));
// ---------- Neue ID in zwei Schritten ----------
let pic14=null;
function schritt14(n){$("su1").hidden=n!==1;$("su2").hidden=n!==2;$("setup").scrollTop=0;if(n===2)$("pin1").focus()}
$("start").onclick=()=>{schritt14(1);show("setup")};
$("suback").onclick=()=>{if(!$("su2").hidden)schritt14(1);else show("intro")};
$("sugo").onclick=()=>{const n=cleanName($("newname").value);if(n&&reservedName(n))return fail(new Error(_T("Dieser Name ist für den Kundendienst reserviert. Bitte nimm einen anderen.")));schritt14(2)};
$("suskip").onclick=()=>{$("newname").value="";schritt14(2)};
$("newname").onkeydown=e=>{if(e.key==="Enter"){e.preventDefault();$("sugo").click()}};
$("supic").onclick=()=>$("supicfile").click();
$("supicfile").onchange=async()=>{const f=$("supicfile").files[0];$("supicfile").value="";if(!f)return;try{const p=await avatarPhoto(f),g=await avatarPhoto(f,900,400000);pic14={p,g};bildZeig14($("supic"),p)}catch(err){fail(err)}};
{const s=showWelcome;showWelcome=function(){s();myQrUrl().then(u=>{$("wqr14").innerHTML=qrSvg(u)}).catch(()=>{$("wqr14").hidden=true})}}
// ---------- ID hierher holen: erst fragen, welcher Weg ----------
function hol14(art){$("mv1").hidden=!!art;$("mv2").hidden=!art;$("mvt").textContent=art==="alt"?_T("Vom alten Handy"):art==="weg"?_T("Aus der Sicherung"):_T("Hol deine ID hierher");
  $("mvtx").textContent=art==="alt"?_T("Öffne auf dem alten Handy Profil → Konto und Sicherung → „Auf neues Handy umziehen“. Du bekommst eine Datei und einen Code."):_T("Nimm deine Sicherungs-Datei und den Code dazu. Danach brauchst du dein Passwort. Chats sind nicht dabei.")}
$("mvalt").onclick=()=>hol14("alt");$("mvweg").onclick=()=>hol14("weg");
// ---------- Sicherung als eigene Seite ----------
{const p=page;page=function(n){p(n);$("savebox").open=n==="sichern"}}
// ---------- Sicherheitsstatus: Was kann ich tun, was schützt, was fehlt ----------
function stand14(){
  const ids=Object.keys(me.contacts||{}).filter(id=>!(me.blocked||{})[id]&&!isSup(id)),vf=id=>(me.verified||{})[id]&&(me.vby||{})[id]===me.verified[id],offen=ids.filter(id=>!vf(id)).sort((a,b)=>who(a).localeCompare(who(b),"de"));
  const tf=id=>(me.tofu||{})[id]&&(me.tby||{})[id]===me.tofu[id];
  const tun=offen.slice(0,c14).map(id=>zeile14("",who(id)+_T(" prüfen"),tf(id)?_T("Bisher nur im Chat bestätigt"):(me.verified||{})[id]?_T("Deine Seite ist fertig, die andere fehlt"):_T("Bisher geht nur eine erste Nachricht"),()=>chat(id).then(hin14).catch(fail),{av:id}));
  if(offen.length>c14)tun.push(zeile14("users",_T("Alle anzeigen"),"",()=>{c14=999;stand14()},{w:String(offen.length)}));
  $("st_tunh").hidden=$("st_tun").hidden=!tun.length;$("st_tun").replaceChildren(...tun);
  const gut=[],fehlt=[];
  for(const [s,ico,t] of [["e2e","lock",_T("Ende-zu-Ende")],["vault","db",_T("Daten auf dem Handy")],["upd","shield",_T("Schutz vor falschen Updates")],["audit","search",_T("Unabhängige Prüfung")]]){
    const b=$("sb_"+s);if(b.classList.contains("good"))gut.push(zeile14(ico,t,"",null,{w:b.textContent,wc:"gut"}));
    else fehlt.push(zeile14(ico,t,s==="audit"?_T("Noch hat keine Fachfirma die App geprüft"):$("ss_"+s).textContent,null,s==="audit"?{}:{w:b.textContent,wc:"warn"}));
  }
  $("st_ok").replaceChildren(...gut);$("st_fehlth").hidden=$("st_fehlt").hidden=!fehlt.length;$("st_fehlt").replaceChildren(...fehlt);
}
let c14=4;
{const f=fillSecStat;fillSecStat=function(){f();stand14()}}
