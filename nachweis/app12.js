// ---------- Neues Aussehen (Version 1.2) ----------
// Untere Leiste: Einstellungen, Chats, Kontakte, Profil sind vier gleichwertige Wurzeln.
$("navset").onclick=()=>{if(curTab()==="settings"){if(curPage()!=="main")page("main");else scrollTo({top:0,behavior:"smooth"})}else tab("settings")};
$("navme").onclick=()=>{if(curTab()==="settings"&&curPage()==="account")return scrollTo({top:0,behavior:"smooth"});tab("settings");page("account")};
// Eigenes Profil
$("meedit").onclick=()=>editOpen();
$("meinfo").onclick=()=>{if(!(me.profile||{}).i)editOpen("myinfo")};
function editOpen(f){newPic=null;newBig=null;showProfile();$("pedit").hidden=false;$("pedit").scrollTop=0;if(f)$(f).focus()}
function editClose(){newPic=null;newBig=null;$("pedit").hidden=true;$("error").textContent="";showProfile()}
$("pecancel").onclick=editClose;
$("myinfo").addEventListener("input",infoN);
function infoN(){$("myinfon").textContent=$("myinfo").value.length+"/60"}
// So sehen dich andere: genau das, was die App verschickt (kleines Bild, Name, Info).
$("mesee").onclick=()=>{
  const pr=me.profile||{};paint($("seeav"),me.id);$("seen").textContent=pr.n||me.id;$("seei").textContent=pr.i||"";$("seei").hidden=!pr.i;$("sosehen").hidden=false;
};
$("seex").onclick=()=>{$("sosehen").hidden=true};
// Kontakt: Bild groß ansehen
function avBig(src){$("avbigi").src=src;$("avbig").hidden=false}
$("avbig").onclick=()=>{$("avbig").hidden=true;$("avbigi").removeAttribute("src")};
$("okline").onclick=()=>toSafety();
$("mediaall").onclick=()=>{const c=open;if(c){c.allPics=true;fillMedia(c).catch(()=>{})}};
$("blockrep").onclick=()=>{
  const c=open;if(!c||c.gid)return;const b=!!(me.blocked||{})[c.id];
  choose(who(c.id),_T("Blockieren heißt: Du bekommst nichts mehr von dieser ID. Melden geht an den Entwickler."),
    [[b?_T("Blockierung aufheben"):_T("Blockieren"),()=>$("block").onclick()],[_T("Melden"),()=>$("reportuser").onclick()]]);
};
// Chat: Kopf und Eingabe schweben über den Nachrichten. Der freie Platz unten folgt der Höhe der Leisten.
{const u=$("unten"),m=$("msgs");let h=0;
 const fit=()=>{const n=Math.round(u.getBoundingClientRect().height);if(!n||n===h)return;h=n;$("chat").style.setProperty("--unten12",n+"px");if(open&&open.pin!==false)m.scrollTop=m.scrollHeight};
 if("ResizeObserver" in window)new ResizeObserver(fit).observe(u);
 const o=new MutationObserver(()=>{$("chat").style.setProperty("--oben12",$("findbar").hidden?"0px":"58px")});o.observe($("findbar"),{attributes:true,attributeFilter:["hidden"]});
}
// Linie „Neue Nachrichten“ beim Öffnen eines Chats
function neuLinie(c){
  const box=$("msgs"),inc=[...box.children].filter(x=>x.rec&&!x.rec.mine),el=c.neu>0&&inc[Math.max(0,inc.length-c.neu)];c.neu=0;if(!el)return false;
  const l=document.createElement("div");l.className="neul";l.textContent=_T("Neue Nachrichten");box.insertBefore(l,el);fotoRaster();
  box.scrollTop=l.offsetTop-box.offsetTop-parseFloat(getComputedStyle(box).paddingTop)-6;c.pin=box.scrollHeight-box.scrollTop-box.clientHeight<90;return true;
}
// Mehrere Fotos hintereinander als Raster. Jedes Foto bleibt eine eigene Nachricht (antippen, halten, löschen wie immer).
function fotoRaster(){
  const F=["fg","fw","fl","fr","fa","fe","fz"],box=$("msgs");let run=[];
  const ok=el=>el.rec&&el.classList.contains("pic")&&!el.classList.contains("vid")&&!el.rec.reply&&!el.rec.star&&!el.rec.fail&&!el.querySelector(".rx,.quote");
  const end=()=>{const r=run;run=[];if(r.length<2){if(r[0])r[0].classList.remove(...F);return}
    const odd=r.length%2;r.forEach((el,i)=>{const w=odd&&!i,k=(i-odd)%2,last=i===r.length-1,want=["fg",w?"fw":k?"fr":"fl"];
      if(i<(odd?1:2))want.push("fa");if(i>=r.length-2&&!w)want.push("fe");if(last)want.push("fz");for(const f of F)el.classList.toggle(f,want.includes(f))})};
  for(const el of box.children){
    if(!ok(el)){end();if(el.classList.contains("fg"))el.classList.remove(...F);continue}
    const p=run[run.length-1];
    if(p&&(p.rec.mine!==el.rec.mine||p.rec.peer!==el.rec.peer||Number(el.dataset.at)-Number(p.dataset.at)>120000))end();
    run.push(el);
  }
  end();
}
