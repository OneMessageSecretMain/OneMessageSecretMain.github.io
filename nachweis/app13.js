// ---------- Einstellungen leichter bedienen (Version 1.3) ----------
// Farbe, Design, Schriftgröße und Blasenform: direkt antippen statt erst ein Fenster zu öffnen.
// Das echte <select> bleibt versteckt und steuert weiter alles.
{const FARBE={green:"#30d158",blue:"#3b9eff",violet:"#a78bfa",orange:"#ff9f0a"},KURZ={auto:_T("Auto"),light:_T("Hell"),dark:_T("Dunkel"),oled:_T("Schwarz")},segs=[];
 for(const k of ["theme","accent","font","bubble"]){
  const sel=document.querySelector('[data-sel="'+k+'"]'),row=sel.closest(".row"),g=document.createElement("div"),name=pickTitle(sel);g.className="seg13"+(k==="theme"?" breit":"");g.setAttribute("role","radiogroup");g.setAttribute("aria-label",name);
  [...sel.options].forEach((o,i)=>{
    const b=document.createElement("button");b.type="button";b.setAttribute("role","radio");b.setAttribute("aria-label",o.textContent);b.dataset.v=o.value;
    if(k==="accent"){const p=document.createElement("i");p.className="pkt";p.style.setProperty("--f",FARBE[o.value]);b.append(p)}
    else if(k==="bubble"){const p=document.createElement("i");p.className="bl "+o.value;b.append(p)}
    else if(k==="font"){b.textContent="A";b.style.setProperty("font-size",[.8,1,1.25,1.5][i]+"rem","important")}
    else b.textContent=KURZ[o.value];
    b.onclick=e=>{e.preventDefault();e.stopPropagation();if(sel.value!==o.value){sel.value=o.value;sel.dispatchEvent(new Event("change",{bubbles:true}))}zeig()};
    g.append(b);
  });
  const zeig=()=>{for(const b of g.children)b.setAttribute("aria-checked",String(b.dataset.v===sel.value))};
  sel.classList.add("picked");row.classList.add("wahl13");row.append(g);row.addEventListener("click",e=>{if(!e.target.closest("button"))e.preventDefault()});segs.push(zeig);zeig();
 }
 const sp=syncPicks;syncPicks=function(){sp();for(const f of segs)f()};
}
// „Ziffern mischen“ gibt es nur beim PIN-Feld. Sonst steht die Zeile nur im Weg.
{const qv=qView;qView=function(){qv();document.querySelector('[data-set="pinShuffle"]').closest(".row").hidden=!(me&&me.q&&me.q.mode==="pin")}}
$("pwgo").onclick=()=>{page("konto");setTimeout(()=>zeigStelle($("pwform").closest("details")),380)};
// Eine Stelle zeigen: aufklappen, in die Mitte holen, kurz hervorheben.
function zeigStelle(el){
  if(!el)return;if(el.tagName==="DETAILS")el.open=true;
  el.scrollIntoView({block:"center",behavior:matchMedia("(prefers-reduced-motion: reduce)").matches||setting("calm")?"auto":"smooth"});
  el.classList.remove("zeig13");void el.offsetWidth;el.classList.add("zeig13");el.addEventListener("animationend",()=>el.classList.remove("zeig13"),{once:true});
}
// Suche: findet jede Zeile in jeder Unterseite, auch mit anderen Wörtern. Läuft nur auf dem Gerät, nichts wird gespeichert.
const SUCH13={
  push:"mitteilungen klingeln nachricht notification notifications",sound:"klang laut leise lautlos sound",tone:"klang klingelton sound",vibrate:"vibration brummen",quiet:"nacht schlafen nicht stören lautlos quiet",
  lockAfter:"sperre sperrzeit timeout lock",qmode:"pin code taschenrechner tarnung passwort",bioset:"face id touch id fingerabdruck gesicht biometrie",pinShuffle:"pin zahlen",
  blockUnknown:"fremde spam anfragen",readReceipts:"gelesen haken häkchen blau read",typing:"tippt tippen online",preview:"vorschau text chatliste",cover:"app übersicht verstecken",
  decoy:"fake server metadaten",jitter:"verzögerung uhrzeit metadaten",reverify:"schlüssel sicherheitsnummer",vlinkHours:"link",idleDays:"konto löschen inaktiv",
  defTtl:"verschwinden timer ablaufen automatisch löschen",photoSize:"bilder kamera auflösung",disguise:"sprachnachricht verzerren anonym",enterSend:"return absenden",sortChats:"reihenfolge ordnen",noSuggest:"autokorrektur tastatur wörterbuch",keepDays:"alte nachrichten aufräumen",
  theme:"dunkel hell nachtmodus dark light schwarz weiß",accent:"grün blau lila orange",font:"text größer kleiner lesbar",wall:"hintergrundbild tapete",showPics:"avatar bilder",colorAvatars:"avatar farben",bubble:"rund eckig",compact:"klein eng liste",calm:"bewegung effekte"
};
let such13=null;
function suchListe(){
  const r=[],text=n=>[...n.childNodes].filter(x=>x.nodeType===3||x.id==="bioname").map(x=>x.textContent).join("").replace(/\s+/g," ").trim();
  const dazu=(t,ort,w,ico,go)=>{if(t&&!r.some(x=>x.t===t&&x.ort===ort))r.push({t,ort,w:(w||"").toLowerCase(),ico,go})};
  dazu(_T("Profilbild ändern"),_T("Profil"),"foto avatar bild name info",'<svg class="ic" aria-hidden="true"><use href="#i-user"/></svg>',()=>{page("account");editOpen()});
  dazu(_T("Name und Info ändern"),_T("Profil"),"status über mich nickname",'<svg class="ic" aria-hidden="true"><use href="#i-pen"/></svg>',()=>{page("account");editOpen("myname")});
  dazu(_T("Jetzt sperren"),_T("Einstellungen"),"abmelden ausloggen logout sperre",icon("lock"),()=>lock());
  for(const pg of document.querySelectorAll("[data-tab=settings] [data-page]")){
    const id=pg.dataset.page,h=pg.querySelector("h1");if(["account","report","stars","discover"].includes(id)||!h)continue;const ort=h.textContent.trim();
    for(const el of pg.querySelectorAll(".row,summary,#clearall")){
      if(el.closest("[hidden]")&&el.closest("[hidden]")!==pg||el.closest("#sethits,#panicform,#blockedwrap,#supfpbox"))continue;
      const sp=el.querySelector("span");if(!sp)continue;const t=text(sp)||sp.textContent.trim(),c=el.querySelector("[data-set],[data-sel],#qmode,#push,#bioset"),k=c&&(c.dataset.set||c.dataset.sel||c.id),i=el.querySelector(".tile,.ai"),m=el.querySelector("small.more"),f=el.closest("details");
      dazu(t,id==="main"?_T("Einstellungen"):ort,(SUCH13[k]||"")+" "+(el.dataset.hint||"")+" "+(m?m.textContent:"")+" "+(k==="tone"?"":[...el.querySelectorAll("option")].map(o=>o.textContent).join(" ")),i?i.innerHTML:icon("info"),
        el.matches("button.nav,#panicnow,#pushtest")&&id==="main"?()=>el.click():()=>{page(id);setTimeout(()=>zeigStelle(f&&el.tagName==="SUMMARY"?f:el),380)});
    }
  }
  return r;
}
function suche13(){
  const q=$("qs").value.toLowerCase().replace(/\s+/g," ").trim(),pg=document.querySelector("[data-page=main]");pg.classList.toggle("sucht",!!q);if(!q){$("sethits").hidden=$("setnix").hidden=true;such13=null;return}
  such13=such13||suchListe();const ws=q.split(" ");
  const rang=x=>{const t=x.t.toLowerCase();if(!ws.every(w=>t.includes(w)||x.w.includes(w)||x.ort.toLowerCase().includes(w)))return 0;return t.startsWith(q)?5:t.split(/[\s-]+/).some(y=>y.startsWith(ws[0]))?4:t.includes(ws[0])?3:x.w.split(" ").some(y=>y.startsWith(ws[0]))?2:q.length>2?1:0};
  const hits=such13.map(x=>[rang(x),x]).filter(x=>x[0]).sort((a,b)=>b[0]-a[0]).slice(0,12);
  $("sethits").replaceChildren(...hits.map(([,x])=>{
    const b=document.createElement("button"),i=document.createElement("i"),s=document.createElement("span"),o=document.createElement("small");b.type="button";b.className="row nav";i.className="tile";i.innerHTML=x.ico;s.append(x.t);o.textContent=x.ort;s.append(o);b.append(i,s);b.insertAdjacentHTML("beforeend",icon("next"));
    b.onclick=()=>{$("qs").blur();x.go()};return b;
  }));
  $("sethits").hidden=!hits.length;$("setnix").hidden=!!hits.length;
}
$("qs").addEventListener("input",suche13);
$("qs").addEventListener("keydown",e=>{if(e.key==="Enter"){e.preventDefault();$("qs").blur()}});
function sucheLeer(){if($("qs").value){$("qs").value="";suche13()}}
{const t=tab;tab=function(n){if(n!=="settings"||curTab()!=="settings")sucheLeer();return t(n)}}
// Das Datum klebt beim Scrollen oben. Steht der Chat still, verschwindet es, sonst liegt es auf dem Text.
{const m=$("msgs");let t=0;const klebt=d=>{const n=d.nextElementSibling;return n&&n.getBoundingClientRect().top<d.getBoundingClientRect().bottom};
 m.addEventListener("scroll",()=>{for(const d of m.querySelectorAll(".day.weg"))d.classList.remove("weg");clearTimeout(t);t=setTimeout(()=>{for(const d of m.querySelectorAll(".day"))d.classList.toggle("weg",!!klebt(d))},900)},{passive:true});}
// ---------- Nachrichten-Menü (Version 1.3) ----------
// Reaktionen über der Nachricht, Menü darunter. Reicht der Platz nicht, rückt nur die Nachricht ein Stück hoch oder runter.
let ort13=null;
function ctxPlace(neu){
  const el=selected,sh=$("sheet"),re=$("reacts");if(!el||sh.hidden)return;
  if(!ort13||neu===true||ort13.el!==el){el.style.transition="none";el.style.setProperty("--hoch13","0px");const r=el.getBoundingClientRect();ort13={el,top:r.top,h:r.height,left:r.left,right:r.right};void el.offsetWidth;el.style.transition=""}
  const cs=getComputedStyle($("msgs")),oben=Math.max(12,(parseFloat(cs.paddingTop)||80)-64),W=innerWidth,H=innerHeight,w=Math.min(324,W-24),pad=12,g=8,o=ort13,haupt=!$("mmain").hidden,rh=haupt?re.offsetHeight+g:0;
  sh.style.width=w+"px";sh.style.maxHeight="";const h=sh.offsetHeight,unten=H-pad-20;
  let y=Math.max(oben+rh,Math.min(o.top,unten-h-g-o.h));
  let top=y+o.h+g;if(top+h>unten)top=Math.max(oben+rh+Math.min(o.h,90),unten-h);
  if(top+h>H-pad)sh.style.maxHeight=H-pad-top+"px";
  const mine=el.classList.contains("me"),links=b=>Math.max(pad,Math.min(mine?o.right-b:o.left,W-pad-b));
  el.style.setProperty("--hoch13",Math.round(y-o.top)+"px");
  // Sehr lange Nachricht: unter dem Menü abschneiden, damit nichts durchblitzt.
  const rest=Math.round(y+o.h-(top-g));el.style.clipPath=rest>1?"inset(0 0 "+rest+"px 0 round 18px)":"";
  sh.style.top=Math.round(top)+"px";sh.style.left=Math.round(links(w))+"px";
  if(haupt){re.style.top=Math.round(y-rh)+"px";re.style.left=Math.round(links(re.offsetWidth))+"px"}
}
// Gedrückt halten öffnet das Menü bei jeder Nachricht. Bei Fotos und Videos ging das bisher kaum, weil Antippen sie öffnet.
{const m=$("msgs");let t=0,x=0,y=0;const aus=()=>{clearTimeout(t);t=0};
 m.addEventListener("pointerdown",e=>{aus();const el=e.target.closest(".msg");if(!el||!el.rec||selected||e.button>0||e.target.closest("a,.pollopt,.vp,input"))return;x=e.clientX;y=e.clientY;
  t=setTimeout(()=>{t=0;if(selected||!el.isConnected)return;clearTimeout(tapT);buzz10();msgTap({target:el});
    const blk=ev=>{ev.stopImmediatePropagation();ev.preventDefault()},weg=()=>setTimeout(()=>{removeEventListener("click",blk,true)},350);addEventListener("click",blk,true);addEventListener("pointerup",weg,{once:true});addEventListener("pointercancel",weg,{once:true})},430)},{passive:true});
 m.addEventListener("pointermove",e=>{if(t&&Math.hypot(e.clientX-x,e.clientY-y)>9)aus()},{passive:true});
 for(const n of ["pointerup","pointercancel","scroll"])m.addEventListener(n,aus,{passive:true});
 m.addEventListener("contextmenu",e=>{if(e.target.closest(".msg"))e.preventDefault()});}
