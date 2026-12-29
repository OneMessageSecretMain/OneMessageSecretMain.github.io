// ---------- Version 1.8 ----------
// Umstieg: „Stimme verstellen“ ist neu am Anfang aus. Wer es bisher nie umgestellt hatte, behält es an.
const NEU18=["disguise","noSuggest","newDevWarn"];
function um18(){
  if(!me||me.m18)return;
  if(me.disguise===undefined)me.disguise=true;
  if(me.hs&&me.hs.alt){const voll=Object.entries(HS17).every(([k,v])=>NEU18.includes(k)||String(k==="idleLock"?me.idleLock||"0":setting(k)??false)===String(v));
    for(const k of NEU18){me.hs.alt[k]=me[k]===undefined?null:me[k];if(voll)me[k]=HS17[k]}}
  me.m18=1;save();flushSave();for(const x of document.querySelectorAll("[data-set]"))x.checked=setting(x.dataset.set);look();
}
{const e0=enter;enter=async function(...a){const r=await e0.apply(this,a);um18();return r}}
// ---------- Hinweise unten: über der Navigation, dem Schreibfeld oder dem Knopf ----------
function toastOrt(){
  const t=$("toast");if(t.hidden)return;
  const da=id=>{const e=$(id);return e&&!e.hidden&&e.getBoundingClientRect().height>0?e:null},oben=e=>e.getBoundingClientRect().top;
  let y=innerHeight-24;const s=da("seite14"),c=da("chat");
  if(da("photoprev")||da("vidprev")||da("viewer")||da("vplay"))y=innerHeight-150;
  else if(s)y=oben($("s14go"));
  else if(c&&$("info").hidden&&$("unten").getBoundingClientRect().height)y=oben($("unten"));
  else if(da("home")){const n=document.querySelector("#home nav");if(n&&n.getBoundingClientRect().height)y=oben(n)}
  if(da("fen14"))y=Math.min(y,oben(document.querySelector("#fen14 .fbox")));
  const u=da("undo15");if(u)y=Math.min(y,oben(u));
  const vv=window.visualViewport;if(vv)y=Math.min(y,vv.offsetTop+vv.height);
  t.style.setProperty("--tb",Math.max(12,Math.min(innerHeight-90,innerHeight-y+10))+"px");
}
new MutationObserver(toastOrt).observe($("toast"),{attributes:true,attributeFilter:["hidden"],childList:true});
setInterval(()=>{if(!$("toast").hidden)toastOrt()},300);if(window.visualViewport)visualViewport.addEventListener("resize",toastOrt);addEventListener("resize",toastOrt);
// ---------- Jede Zeile hat ihr eigenes Symbol ----------
{const Z={theme:"moon",accent:"palette",face:"schrift",font:"text",wall:"photo",bubble:"chat",showPics:"user",colorAvatars:"tropfen",compact:"reihen",calm:"wind",
  lockAfter:"lock",qmode:"key",bioset:"face",pinShuffle:"misch",blockUnknown:"ban",readReceipts:"check",hideMsgs:"eyeoff",typing:"pen",preview:"vorschau",cover:"lagen",newDevWarn:"phone",
  decoy:"maske",jitter:"timer",reverify:"shield",vlinkHours:"link",idleDays:"weguser",push:"bell",sound:"laut",tone:"note",vibrate:"vibr",quiet:"moon",
  defTtl:"timer",keepDays:"kalender",enterSend:"enter",noSuggest:"text",photoSize:"photo",disguise:"mic",sortChats:"updown"},
 N={hs17:"schildh",tm17:"uhr",cl17:"chatlock",pwgo:"pw",nf17:"sos",hr16:"sos",fp16:"alarm",nk16:"users",support:"ring",pushtest:"send2"},O={secstat:"shield",meta:"server",expert:"regler",privacy:"eyeoff"};
 const setz=(row,i)=>{const t=row&&row.querySelector(":scope>.tile,:scope>.ai");if(t)t.innerHTML=icon(i)};
 for(const c of document.querySelectorAll("[data-tab=settings] :is([data-set],[data-sel],#qmode,#push,#bioset)")){const k=c.dataset.set||c.dataset.sel||c.id;if(Z[k])setz(c.closest(".row"),Z[k])}
 for(const k in N)setz($(k),N[k]);for(const k in O)for(const r of document.querySelectorAll('[data-page=security] [data-open="'+k+'"]'))setz(r,O[k]);
 setz(document.querySelector("#panicbox>summary"),"flamme")}
// ---------- Kleine Erklärung nur dort, wo man sonst nicht genau weiß, was gemeint ist ----------
function info18(){const T18=@@INFO@@;
 const name=sp=>[...sp.childNodes].filter(n=>n.nodeType===3).map(n=>n.textContent).join("").trim(),alle=new Map(Object.entries(T18).map(([k,v])=>[_T(k),v]));
 for(const row of document.querySelectorAll("[data-tab=settings] .row")){
  const sp=row.querySelector(":scope>span");if(!sp)continue;const v=alle.get(name(sp));
  if(row.matches("label")&&!row.querySelector("#qmode,#push,#reportinfo"))for(const x of sp.querySelectorAll("button.i,small.more"))x.remove();
  if(!v)continue;delete row.dataset.hint;for(const x of sp.querySelectorAll(":scope>small:not([id])"))if(row.matches("label"))x.remove();
  const b=neu14("span","i i18","i"),m=neu14("small","more",_T(v));m.hidden=true;b.setAttribute("role","button");b.tabIndex=0;b.setAttribute("aria-label",_T("Was macht das?"));b.setAttribute("aria-expanded","false");
  const um=e=>{e.preventDefault();e.stopPropagation();m.hidden=!m.hidden;b.classList.toggle("on",!m.hidden);b.setAttribute("aria-expanded",String(!m.hidden))};
  b.onclick=um;b.onkeydown=e=>{if(e.key==="Enter"||e.key===" ")um(e)};
  const t=[...sp.childNodes].filter(n=>n.nodeType===3&&n.textContent.trim()).pop();t.after(b);sp.append(m);sp.classList.add("mit18");
 }}
// ---------- Alle Emojis als Reaktion ----------
// Nur ein einzelnes Emoji zählt als Reaktion. Die Zeichen, mit denen die App intern arbeitet, gehören nicht dazu.
function emoOk18(x){return typeof x==="string"&&x.length>0&&x.length<=32&&![EDIT,PART,TYPE,VOTE].includes(x)&&!/[\s\p{L}\p{N}]/u.test(x.replace(/[0-9#*]\ufe0f?\u20e3/u,"\u20e3"))&&(/\p{Emoji_Presentation}|\ufe0f|\p{Regional_Indicator}/u.test(x))&&(!segm||[...segm.segment(x)].length===1)}
// Emoji-Liste: unicode-emoji-json (MIT, Mu-An Chiou). Namen für die Suche: emojibase-data 18 (MIT, Miles Johnson).
const EMO18=@@EMOJI@@,EMONAM18=@@EMONAMEN@@,EMOG18=EMO18.map(g=>g.split(" ").filter(emoOk18)),EMON18=["Zuletzt verwendet","Gesichter","Menschen","Tiere und Natur","Essen und Trinken","Reisen und Orte","Aktivitäten","Gegenstände","Symbole","Flaggen"];
async function react18(emo){
  const el=selected,c=open;if(!el||!c)return;closeSheet();
  const mine=(((me.reacts||{})[c.id]||{})[el.key]||{})[me.id],e=mine===emo?"":emo;
  setReact(c.id,el.key,me.id,e);decorate(c,el);
  try{
    if(!c.gid&&(me.blocked||{})[c.id])throw new Error(_T("Du hast diesen Kontakt blockiert."));
    const plain=(c.gid?groupHead(c.gid,randomId()):"")+REACT+JSON.stringify({id:el.key,e});
    for(const peer of c.peers)await send(peer,plain,true);
  }catch(err){fail(err)}
}
$("mehr18").onclick=()=>{
  const el=selected,c=open;if(!el||!c)return;closeSheet();
  const zul=(me.emo||[]).filter(x=>typeof x==="string"&&emoOk18(x)).slice(0,16),gr=[zul,...EMOG18],box=neu14("div","emo18"),reiter=neu14("div","emor18"),feld=neu14("div","emof18"),such=neu14("input","emos18"),nur=neu14("p","still14",_T("Kontakte mit einer älteren Version sehen nur die sechs Standard-Emojis."));
  const alle=EMO18.join(" ").split(" "),fuell=l=>{feld.replaceChildren(...l.map(x=>{const b=neu14("button","",x);b.type="button";b.onclick=()=>{fensterZu14();if(open!==c)return;if(!EMOJI.includes(x)){me.emo=[x,...zul.filter(y=>y!==x)].slice(0,16);save()}selected=el;react18(x)};return b}));feld.scrollTop=0},zeig=n=>{such.value="";for(const b of reiter.children)b.setAttribute("aria-pressed",String(Number(b.dataset.n)===n));fuell(gr[n])};
  such.type="search";such.placeholder=_T("Suchen");such.autocomplete="off";such.setAttribute("aria-label",_T("Emoji suchen"));let nam=null;
  such.oninput=()=>{const w=such.value.toLowerCase().split(/\s+/).filter(Boolean);if(!w.length)return zeig(1);for(const b of reiter.children)b.setAttribute("aria-pressed","false");nam=nam||EMONAM18.map(t=>t.split("|"));fuell(alle.filter((x,i)=>emoOk18(x)&&nam.some(l=>w.every(v=>l[i].includes(v)))).slice(0,120));if(!feld.children.length)feld.append(neu14("p","still14",_T("Nichts gefunden.")))};
  gr.forEach((g,n)=>{if(!g.length)return;const b=neu14("button","",n?g[0]:"🕘");b.type="button";b.dataset.n=n;b.setAttribute("aria-label",_T(EMON18[n]));b.title=_T(EMON18[n]);b.onclick=()=>zeig(n);reiter.append(b)});
  box.append(such,reiter,feld);fenster14(_T("Reaktion auswählen"),null,box,nur);zeig(zul.length?0:1);
};
// ---------- Fotos zuschneiden und drehen ----------
// Gearbeitet wird auf dem ungepressten Bild, damit mehrfaches Drehen nichts verschlechtert. Erst am Ende entsteht wieder ein JPEG ohne Zusatzdaten.
const cv18=new Map();let zs18=null;
async function bild18(u){if(cv18.has(u))return cv18.get(u);const i=new Image();i.src=u;await i.decode();const c=document.createElement("canvas");c.width=i.naturalWidth;c.height=i.naturalHeight;c.getContext("2d").drawImage(i,0,0);return c}
function jpeg18(c){
  for(let k=1;k>.2;k*=.8)for(const q of [.88,.78,.66]){
    let x=c;if(k<1){x=document.createElement("canvas");x.width=Math.max(1,Math.round(c.width*k));x.height=Math.max(1,Math.round(c.height*k));x.getContext("2d").drawImage(c,0,0,x.width,x.height)}
    const u=x.toDataURL("image/jpeg",q);if(u.length<300000)return u}
  throw new Error(_T("Das Foto ist zu groß."));
}
function tausch18(p,at,c){if(photoNow!==p)return;const u=jpeg18(c);cv18.set(u,c);p.urls[at]=u;ppDraw()}
$("pprot").onclick=async()=>{const p=photoNow;if(!p||zs18)return;const at=p.at;try{const c=await bild18(p.urls[at]),n=document.createElement("canvas");n.width=c.height;n.height=c.width;const g=n.getContext("2d");g.translate(n.width,0);g.rotate(Math.PI/2);g.drawImage(c,0,0);tausch18(p,at,n)}catch(e){fail(e)}};
function zsAus18(){if(!zs18)return;zs18.el.remove();zs18=null;$("photoprev").classList.remove("zu18")}
$("ppcut").onclick=async()=>{
  const p=photoNow;if(!p||zs18)return;const at=p.at,img=$("ppimg"),ph=document.querySelector("#photoprev .ph");
  try{
    const c=await bild18(p.urls[at]);if(photoNow!==p||p.at!==at)return;$("photoprev").classList.add("zu18");await new Promise(r=>requestAnimationFrame(r));
    const a=ph.getBoundingClientRect(),b=img.getBoundingClientRect(),el=neu14("div","zs18"),r=neu14("div","zsr18"),st={el,p,at,c,x:0,y:0,w:b.width,h:b.height,W:b.width,H:b.height,f:0};
    el.style.cssText="left:"+(b.left-a.left)+"px;top:"+(b.top-a.top)+"px;width:"+b.width+"px;height:"+b.height+"px";
    const mal=()=>{r.style.left=st.x+"px";r.style.top=st.y+"px";r.style.width=st.w+"px";r.style.height=st.h+"px"};
    for(const e of ["ol","or","ul","ur"]){const g=neu14("i","zsg18 "+e);g.dataset.e=e;r.append(g)}
    let z=null;const M=Math.min(48,b.width,b.height);
    r.addEventListener("pointerdown",e=>{e.preventDefault();z={e:e.target.dataset.e||"",X:e.clientX,Y:e.clientY,x:st.x,y:st.y,w:st.w,h:st.h};try{r.setPointerCapture(e.pointerId)}catch{}});
    r.addEventListener("pointermove",e=>{if(!z)return;const dx=e.clientX-z.X,dy=e.clientY-z.Y,k=(v,lo,hi)=>Math.max(lo,Math.min(hi,v));
      if(!z.e){st.x=k(z.x+dx,0,st.W-z.w);st.y=k(z.y+dy,0,st.H-z.h)}
      else{if(z.e[1]==="l"){st.x=k(z.x+dx,0,z.x+z.w-M);st.w=z.x+z.w-st.x}else st.w=k(z.w+dx,M,st.W-z.x);if(z.e[0]==="o"){st.y=k(z.y+dy,0,z.y+z.h-M);st.h=z.y+z.h-st.y}else st.h=k(z.h+dy,M,st.H-z.y);if(st.f){let w=st.w,h=w/st.f;const mh=z.e[0]==="o"?z.y+z.h:st.H-z.y;if(h>mh){h=mh;w=h*st.f}if(z.e[1]==="l")st.x=z.x+z.w-w;if(z.e[0]==="o")st.y=z.y+z.h-h;else st.y=z.y;st.w=w;st.h=h}}mal()});
    for(const n of ["pointerup","pointercancel"])r.addEventListener(n,()=>{z=null});
    st.mal=mal;el.append(r);ph.append(el);zs18=st;mal();for(const x of $("ppfmt").children)x.setAttribute("aria-pressed",String(x.dataset.f==="0"));
  }catch(e){$("photoprev").classList.remove("zu18");fail(e)}
};
// Festes Seitenverhältnis: bei Hochformat gilt es hochkant, damit möglichst wenig vom Foto verloren geht.
for(const b of $("ppfmt").children)b.onclick=()=>{const s=zs18;if(!s)return;for(const x of $("ppfmt").children)x.setAttribute("aria-pressed",String(x===b));const q=Number(b.dataset.f);s.f=q&&s.H>s.W?1/q:q;
  if(s.f){s.w=Math.min(s.W,s.H*s.f);s.h=s.w/s.f}else{s.w=s.W;s.h=s.H}s.x=(s.W-s.w)/2;s.y=(s.H-s.h)/2;s.mal()};
$("ppcutx").onclick=zsAus18;
$("ppcutok").onclick=()=>{const s=zs18;if(!s)return;const f=s.c.width/s.W,n=document.createElement("canvas");n.width=Math.max(1,Math.round(s.w*f));n.height=Math.max(1,Math.round(s.h*f));n.getContext("2d").drawImage(s.c,Math.round(s.x*f),Math.round(s.y*f),n.width,n.height,0,0,n.width,n.height);zsAus18();try{tausch18(s.p,s.at,n)}catch(e){fail(e)}};
{const o=photoOff;photoOff=function(){zsAus18();cv18.clear();o()};$("ppx").onclick=()=>zs18?zsAus18():photoOff()}
// ---------- Aufnahme: Pause, Anhören, Weiteraufnehmen ----------
// Jede Pause beendet ein Stück. Zum Anhören und Senden werden die Stücke zusammengesetzt, so wie sie beim Kontakt ankommen.
let hoer18=null;
const zeit18=R=>R.t0===Infinity?R.acc:Date.now()-R.t0;
function hoerAus18(){const a=hoer18;hoer18=null;if(a){a.onended=null;a.pause();a.removeAttribute("src")}$("rech").innerHTML=icon("play");$("rech").setAttribute("aria-label",_T("Anhören"))}
function stueck18(R){
  const teile=[];R.parts=teile;R.rec=new MediaRecorder(R.stream);const rec=R.rec;
  rec.ondataavailable=e=>{if(!R.drop&&e.data&&e.data.size)teile.push(e.data)};
  R.done=new Promise(r=>{rec.onstop=()=>{if(!R.drop&&teile.length)R.segs.push(new Blob(teile,{type:rec.mimeType}));r()}});rec.start();
}
function recPause18(R,um){
  if(recNow!==R||R.t0===Infinity)return;R.acc=Math.min(REC_MAX*1000,Date.now()-R.t0);R.t0=Infinity;R.ton=null;clearTimeout(R.lim);recHold(false);
  if(R.rec.state!=="inactive")R.rec.stop();for(const t of R.stream.getTracks())t.enabled=false;
  $("recbar").classList.add("pause18");$("rech").hidden=false;$("rect").textContent=recFmt(R.acc/1000);$("recp").innerHTML=icon("mic");$("recp").setAttribute("aria-label",_T("Weiter aufnehmen"));
  if(um){$("recn").textContent=_T("Zeit um");$("recbar").classList.add("full");$("recp").hidden=true}
}
recStart=async function(){
  $("error").textContent="";const c=open;if(recNow||recAsk||!c)return;recAsk=true;
  try{
    const stream=await navigator.mediaDevices.getUserMedia({audio:true});
    if(open!==c){stream.getTracks().forEach(t=>t.stop());return}
    const R={c,stream,segs:[],acc:0,t0:Date.now()};stueck18(R);recNow=R;
    R.iv=setInterval(()=>{if(R.t0!==Infinity)$("rect").textContent=recFmt(Math.min(REC_MAX,zeit18(R)/1000))},200);
    // Zeit um: Es wird nichts von allein verschickt, du entscheidest.
    R.lim=setTimeout(()=>recPause18(R,true),REC_MAX*1000);
    recUi(true);if(hold&&!hold.up)recHold(true);
  }catch{hold=null;fail(new Error(_T("Kein Zugriff auf das Mikrofon.")))}finally{recAsk=false}
};
{const r0=recUi;recUi=function(on){hoerAus18();$("recbar").classList.remove("pause18");$("rech").hidden=true;$("recp").hidden=false;$("recp").innerHTML=icon("pause");$("recp").setAttribute("aria-label",_T("Pause"));r0(on)}}
$("recp").onclick=()=>{
  const R=recNow;if(!R)return;if(R.t0!==Infinity)return recPause18(R);
  R.done.then(()=>{if(recNow!==R||R.t0!==Infinity)return;hoerAus18();for(const t of R.stream.getTracks())t.enabled=true;R.t0=Date.now()-R.acc;R.lim=setTimeout(()=>recPause18(R,true),Math.max(0,REC_MAX*1000-R.acc));stueck18(R);
    $("recbar").classList.remove("pause18");$("rech").hidden=true;$("recp").innerHTML=icon("pause");$("recp").setAttribute("aria-label",_T("Pause"))}).catch(fail);
};
async function werte18(blob){
  const ctx=new AudioContext(),audio=await ctx.decodeAudioData(await blob.arrayBuffer());ctx.close();
  const off=new OfflineAudioContext(1,Math.max(1,Math.min(Math.round(audio.duration*8000),8000*REC_MAX)),8000),src=off.createBufferSource();
  src.buffer=audio;src.connect(off.destination);src.start();return (await off.startRendering()).getChannelData(0);
}
async function ton18(R){
  await R.done;if(R.ton)return R.ton;const l=[];for(const b of R.segs)l.push(await werte18(b));
  const n=Math.min(8000*REC_MAX,l.reduce((s,x)=>s+x.length,0)),alle=new Float32Array(Math.max(1,n));let p=0;for(const x of l){const y=x.subarray(0,Math.max(0,n-p));alle.set(y,p);p+=y.length}
  return R.ton=wav(setting("disguise")?disguise(alle):alle);
}
$("rech").onclick=async()=>{
  const R=recNow;if(!R||R.t0!==Infinity)return;if(hoer18)return hoerAus18();
  try{const u=await ton18(R);if(recNow!==R||R.t0!==Infinity||hoer18)return;const a=new Audio(u);hoer18=a;a.onended=hoerAus18;$("rech").innerHTML=icon("pause");$("rech").setAttribute("aria-label",_T("Anhalten"));await a.play()}catch(e){hoerAus18();fail(new Error(_T("Die Aufnahme lässt sich nicht abspielen.")))}
};
$("recgo").onclick=async()=>{
  const R=recNow;if(!R)return;recNow=null;if(R.rec.state==="recording")R.ton=null;recStop(R);recUi(false);
  try{const u=await ton18(R);await post(R.c,VOICE+u);R.c.gid||markChat(R.c.id)}catch(err){fail(err)}
};
// Sprachnachrichten nacheinander: Ist die nächste Nachricht auch eine Sprachnachricht, läuft sie von allein weiter.
function naechste18(box){
  let e=box.closest(".msg");if(!e||!open)return;do{e=e.nextElementSibling}while(e&&!e.classList.contains("msg"));
  if(!e||!e.classList.contains("voice")||setting("hideMsgs"))return;const b=e.querySelector(".vplay");if(b)b.click();
}
// ---------- Einmal ansehen: Fotos und Videos ----------
// Zuerst wird gelöscht, dann gezeigt. Wer die App beim Ansehen verlässt oder neu lädt, kann es nicht noch einmal öffnen.
const onceName18=r=>onceOf(r.text).v?_T("Einmal-Video"):_T("Einmal-Foto");
let onceT18=false;
onceOpen=async function(c,rec,src){
  if(onceT18||onceView)return;onceT18=true;
  try{
    const frisch=await getMsg(rec.mid),x=frisch&&isOnce(frisch)?onceOf(frisch.text):{};let blob=null,v=null;
    if(x.v){v=vidMeta(x.v);const d=v&&await bigGet("v",rec.mid);if(d){const raw=atob(d),u=new Uint8Array(raw.length);for(let i=0;i<raw.length;i++)u[i]=raw.charCodeAt(i);blob=new Blob([u],{type:v.t})}}
    const da=x.v?!!blob:jpgOk(x.p);
    if(!frisch||!isOnce(frisch))return;
    frisch.text=ONCE+JSON.stringify({o:Date.now(),...(x.v?{v:1}:{})});await putMsg(frisch);await bigDel([["v",rec.mid]]);flushSave();
    if(frisch.u&&frisch.peer&&setting("readReceipts"))sendCtl(frisch.peer,RCPT+JSON.stringify({k:"o",u:[frisch.u]}));
    if(!da){if(open===c){dropBubble(rec.mid);render(c).catch(()=>{})}throw new Error(_T("Das Video ist nicht mehr auf diesem Gerät."))}
    if(open!==c||document.hidden)return;
    onceView={chat:c.id,mid:rec.mid};
    if(blob){vidClose();vidAt={rec:frisch,blob,url:URL.createObjectURL(blob),once:1};const w=$("vyv");$("vywho").textContent=_T("Einmal-Video");$("vplay").classList.add("ein18");$("vplay").hidden=false;w.setAttribute("controlsList","nodownload noremoteplayback");w.disablePictureInPicture=true;
      w.onerror=()=>{if(vidAt){vidClose();fail(new Error(_T("Dein Gerät kann dieses Video-Format nicht abspielen.")))}};w.src=vidAt.url;w.play().catch(()=>{})}
    else{const w=$("viewer");w.classList.add("oncev");w.querySelector("img").src=x.p;w.hidden=false;$("oncebar").hidden=false}
  }catch(e){fail(e)}finally{onceT18=false}
};
onceDone=async function(){
  const w=onceView;onceView=null;$("viewer").classList.remove("oncev");$("oncebar").hidden=true;if(!w)return;
  const c=open;if(c&&c.id===w.chat){dropBubble(w.mid);render(c).catch(()=>{})}
};
{const z=vidClose;vidClose=function(){const e=vidAt&&vidAt.once;z();$("vplay").classList.remove("ein18");if(e)onceDone().catch(()=>{})};$("vyx").onclick=()=>vidClose()}
onceEl=function(c,rec){
  const x=onceOf(rec.text),n=x.v||rec.ov?_T("Einmal-Video"):_T("Einmal-Foto"),box=neu14("button","once"),bereit=x.v?!!vidMeta(x.v):jpgOk(x.p),ps=chatPeers(c),auf=ps.filter(p=>((rec.st||{})[p]||{}).op).length;box.type="button";
  const t=n+" · "+(rec.mine?auf?ps.length>1?_T("geöffnet von ")+auf+_T(" von ")+ps.length:_T("geöffnet"):_T("noch nicht geöffnet"):bereit?_T("antippen zum Ansehen"):_T("geöffnet"));
  box.innerHTML=icon(rec.mine?auf?"check":x.v||rec.ov?"film":"photo":bereit?"eye":"check");const sp=neu14("span");once14(sp,t);box.append(sp);box.classList.toggle("ready",!rec.mine&&bereit);
  box.onclick=e=>{e.stopPropagation();if(rec.mine||!bereit)return;onceOpen(c,rec)};return box;
};
$("vpone").onchange=()=>{$("vpt").style.visibility=$("vpone").checked?"hidden":"";if($("vpone").checked)toast(_T("Nach dem Öffnen gelöscht, auch bei dir."))};
// ---------- Update-Schutz verändert: Die App bleibt gesperrt ----------
function swSperr18(){$("swalarm").hidden=false;for(const x of ["lock","home","chat","intro","setup"])$(x).inert=true;if(priv)lock()}
$("swaok").onclick=async()=>{const b=$("swaok");b.disabled=true;await swGuard();b.disabled=false;if(!swBadHash){$("swalarm").hidden=true;for(const x of ["lock","home","chat","intro","setup"])$(x).inert=false}else toast(_T("Weiterhin verändert. Die App bleibt gesperrt."))};
// ---------- Gesperrte ID ----------
function gesperrt18(){if(!me||!$("sperr18").hidden)return;$("sperr18").hidden=false}
$("sp18chat").onclick=()=>{$("sperr18").hidden=true;me&&(gesT18=Date.now())};let gesT18=0;
// Umschläge tragen keinen Absender, der Server kann das Senden also nicht zuordnen. Deshalb sperrt es die App selbst.
{const p0=post;post=async function(c,t,o){if(gesA18)throw new Error(_T("Deine ID wurde gesperrt. Du kannst nichts senden."));return p0(c,t,o)}}
$("sp18weg").onclick=()=>{$("sperr18").hidden=true;gesT18=Date.now();home();tab("settings");page("konto");const d=document.querySelector("[data-page=konto] details.dz");d.open=true;setTimeout(()=>zeigStelle(d),350)};
$("sp18mail").onclick=()=>openMail18();
function openMail18(){navigator.clipboard.writeText("OneMessageSecret@proton.me").then(()=>done(_T("E-Mail-Adresse kopiert.")),()=>{})}
// ---------- Neuer Verifizierungs-Code ----------
// 30 zufällige Ziffern, nur für einen Kontakt, 24 Stunden gültig, einmal benutzbar. Der Code selbst geht nie über unsere Server.
// Wer ihn eingibt, schickt nur eine Prüfsumme darüber, welche Schlüssel seine App sieht. Hat jemand Schlüssel ausgetauscht, passt sie nicht.
const VC18="vc";
function ziffern18(){let s="";while(s.length<30)for(const x of crypto.getRandomValues(new Uint8Array(48)))if(x<250&&s.length<30)s+=x%10;return s}
const codeText18=c=>c.match(/.{5}/g).join(" ");
const codeKey18=async(code,von,an)=>b64(await OMC.argon2id({password:"onemessage-code|"+code,salt:enc.encode("onemessage-code|"+von+"|"+an),parallelism:1,iterations:3,memorySize:65536,hashLength:32,outputType:"binary"}));
async function codeTag18(k,rolle,n,h){const hk=await crypto.subtle.importKey("raw",un64(k),{name:"HMAC",hash:"SHA-256"},false,["sign"]);return b64u(await crypto.subtle.sign("HMAC",hk,enc.encode("onemessage-code|"+rolle+"|"+n+"|"+h)))}
const code18=id=>{const r=(me.vc18||{})[id];return r&&r.exp>Date.now()?r:null},warte18=id=>{const r=(me.vcw18||{})[id];return r&&r.exp>Date.now()?r:null};
const codeWeg18=id=>{if((me.vc18||{})[id]){me.vc18={...me.vc18};delete me.vc18[id];save()}},linkWeg18=id=>{for(const [t,v] of Object.entries(me.vlinks||{}))if(v.id===id&&!v.qr){api("verify_cancel",{...auth(),p_tok:t}).catch(()=>{});delete me.vlinks[t]}save()};
// Die Prüfung selbst muss vor der Verifizierung gesendet werden können, sonst nichts. Enthält nur Zufallswert und Prüfsumme.
function istVc18(plain){if(!plain.startsWith(REACT)||plain.length>400)return false;try{const x=JSON.parse(plain.slice(REACT.length));return x.e===VC18&&Object.keys(x).every(k=>["id","e","k","n","p"].includes(k))}catch{return false}}
const vcSend18=async(id,o)=>send(await pair(id),REACT+JSON.stringify({id:randomId(),e:VC18,...o}),true);
async function codeNeu18(c){const k=c.keys[c.id];if(!k)throw new Error(_T("Schlüssel nicht verfügbar."));const z=ziffern18();me.vc18={...me.vc18,[c.id]:{c:z,k:await codeKey18(z,me.id,c.id),fp:k.fp,exp:Date.now()+864e5,n:0}};save();flushSave()}
async function codeRein18(c,text){
  if(VLINK.test(text))return useVLink(text);
  const z=text.replace(/\D/g,"");if(z.length!==30)throw new Error(_T("Der Code hat 30 Ziffern."));
  if(Object.values(me.vc18||{}).some(r=>r.c===z))throw new Error(_T("Das ist dein eigener Code. Du brauchst den Code deines Kontakts."));
  const id=c.id,k=await keyInfo(id,await serverId(id)),key=await codeKey18(z,id,me.id),n=b64u(crypto.getRandomValues(new Uint8Array(16)));
  me.vcw18={...me.vcw18,[id]:{k:key,n,fp:k.fp,exp:Date.now()+864e5}};if((me.pending||{})[id])accept(id);save();
  try{await vcSend18(id,{k:"2",n,p:await codeTag18(key,2,n,k.hi)})}catch(e){me.vcw18={...me.vcw18};delete me.vcw18[id];save();throw e}
}
function gilt18(f,k){
  me.verified={...me.verified,[f]:k.fp};me.vby={...me.vby,[f]:k.fp};me.vtime={...me.vtime,[f]:Date.now()};afterVerify(f);if((me.pending||{})[f])accept(f);markChat(f);save();
  if(open&&open.id===f&&open.keys){open.keys[f]=k;gate();$("peer").textContent=titleText(f);if(!$("info").hidden)fillInfo()}
  toast(_T("Verifiziert. ")+who(f)+_T(" und du könnt jetzt sicher schreiben."));
}
const zeig18=f=>{if(open&&open.id===f&&open.keys&&!$("info").hidden)fillInfo()};
async function vcIn18(f,x){
  if(x.k==="2"){
    const r=code18(f);if(!r){codeWeg18(f);vcSend18(f,{k:"a",n:x.n}).catch(()=>{});return false}
    const k=await keyInfo(f,await serverId(f));if(code18(f)!==r)return false;
    if(x.p===await codeTag18(r.k,2,x.n,k.ho)&&k.fp===r.fp){codeWeg18(f);linkWeg18(f);gilt18(f,k);await vcSend18(f,{k:"1",n:x.n,p:await codeTag18(r.k,1,x.n,k.ho)});return true}
    const n=r.n+1;if(n>=5)codeWeg18(f);else{me.vc18={...me.vc18,[f]:{...r,n}};save()}
    vcSend18(f,{k:"x",n:x.n}).catch(()=>{});toast(who(f)+(n>=5?_T(" hat fünfmal einen falschen Code eingegeben. Der Code ist jetzt ungültig."):_T(" hat einen falschen Code eingegeben.")));zeig18(f);return false;
  }
  const w=(me.vcw18||{})[f];if(!w||w.n!==x.n)return false;const weg=()=>{me.vcw18={...me.vcw18};delete me.vcw18[f];save()};
  if(x.k==="1"){const k=await keyInfo(f,await serverId(f));if(x.p!==await codeTag18(w.k,1,w.n,k.hi)||k.fp!==w.fp)return false;weg();codeWeg18(f);linkWeg18(f);gilt18(f,k);return true}
  weg();if(open&&open.id===f)$("infonote").textContent="";
  fail(new Error(x.k==="a"?_T("Dieser Code ist abgelaufen oder wurde schon benutzt. Lass dir einen neuen geben."):_T("Der Code passt nicht. Vielleicht ist er vertippt, oder jemand könnte mitlesen. Lass dir einen neuen Code geben und schreib bis dahin nichts Vertrauliches.")));zeig18(f);return false;
}
{const n0=nkIn;nkIn=async function(f,x){return x.e===VC18?vcIn18(f,x):n0(f,x)};
 const v0=vokIn;vokIn=async function(f,x){const r=await v0(f,x);if(r)codeWeg18(f);return r}}
// Code und Prüf-Link gehören nie in den Chat, den sie absichern sollen.
const geheim18=t=>{const z=String(t).replace(/\D/g,"");return Object.values(me.vc18||{}).some(r=>r.exp>Date.now()&&z.includes(r.c))||VLINK.test(t)&&Object.keys(me.vlinks||{}).some(k=>t.includes(k))};
const NEIN18=()=>new Error(_T("Verifizierungs-Code und Prüf-Link dürfen nicht im Chat gesendet werden. Gib sie auf einem anderen Weg weiter."));
{const p0=post;post=async function(c,t,o){if(!t.startsWith("\u0000")&&geheim18(t))throw NEIN18();return p0(c,t,o)};const e0=editGo;editGo=async function(c,t){if(geheim18(t))throw NEIN18();return e0(c,t)}}
function codeUi18(){
  const c=open,box=$("vc18");if(!c||c.gid){box.replaceChildren();return}
  const n=who(c.id),r=code18(c.id),w=warte18(c.id),lauf=f=>async e=>{const b=e&&e.currentTarget;if(b)b.disabled=true;$("infonote").textContent="";try{await f()}catch(x){fail(x)}if(b&&b.isConnected)b.disabled=false};
  const z=[];
  if(r){
    const g=neu14("div","cod18");g.setAttribute("aria-label",codeText18(r.c));for(const x of r.c.match(/.{5}/g))g.append(neu14("span","",x));
    z.push(neu14("h2","",_T("Dein Code für ")+n),g,nkA(_T("Gib ihn beim Treffen oder am Telefon weiter. Gültig bis ")+new Date(r.exp).toLocaleString(LOC,{weekday:"short",hour:"2-digit",minute:"2-digit"})+_T(", einmal benutzbar.")),
      (()=>{const p=neu14("div","kn18");p.append(knopf16(_T("Link senden"),"nka16",()=>$("vlink").onclick()),knopf16(_T("Kopieren"),"nkz16",()=>navigator.clipboard.writeText(codeText18(r.c)).then(()=>done(_T("Code kopiert.")),()=>{})));return p})(),
      nkA(_T("Der Code steht nicht im Link. Der Link lässt sich nur einmal öffnen. Sende beides nie hier im Chat.")),knopf16(_T("Code zurückziehen"),"nkz16",()=>{codeWeg18(c.id);linkWeg18(c.id);fillVerify()}));
  }else z.push(gruppe14(zeile14("key",_T("Code erstellen"),_T("Du gibst ihn ")+n+_T(" am Telefon, oder du sendest einen Link"),lauf(async()=>{await codeNeu18(c);if(open===c)fillVerify()}))));
  if(w)z.push(nkA(_T("Code eingegeben. Warte auf die Bestätigung von ")+n+_T(". Dafür muss dort die App geöffnet werden.")));
  else{
    const f=neu14("form","cof18"),i=neu14("input","hri16"),k=knopf16(_T("Verifizieren"),"nka16",null);i.id="vcin18";i.autocomplete="off";i.inputMode="numeric";i.maxLength=400;i.placeholder=_T("30 Ziffern oder Prüf-Link");i.setAttribute("aria-label",_T("Code oder Prüf-Link eingeben"));k.type="submit";k.onclick=null;
    i.addEventListener("input",()=>{if(/^[\d\s]+$/.test(i.value)){const y=i.value.replace(/\D/g,"").slice(0,30).replace(/(.{5})(?=.)/g,"$1 ");if(i.selectionStart===i.value.length)i.value=y}});
    f.append(i,k);f.onsubmit=async e=>{e.preventDefault();if(k.disabled||!i.value.trim())return;k.disabled=true;$("infonote").textContent="";try{await codeRein18(c,i.value);if(open===c)fillVerify()}catch(x){fail(x)}k.disabled=false};
    z.push(neu14("h2","",_T("Code von ")+n+_T(" eingeben")),f,nkA(_T("Stimmt der Code, seid ihr beide sofort verifiziert. Nach 5 falschen Eingaben wird er ungültig.")));
  }
  box.replaceChildren(...z);
}
{const f0=fillVerify;fillVerify=function(){
  const alt=$("vcin18"),wert=alt&&alt.value;f0();const zu=$("vsteps").hidden,c=open;$("alt18").hidden=zu;$("vmanual").hidden=true;$("vc18").hidden=zu;if(zu)$("vc18").replaceChildren();else codeUi18();
  if(wert&&$("vcin18")&&c===open)$("vcin18").value=wert;
}}
$("qralt18").onclick=()=>showVerifyQr(true);
// ---------- Geführte Einrichtung „Höchster Schutz“ ----------
let nach18=null,g18={};
{const s0=seite14;seite14=function(...a){const g=$("gx18");if(g)g.remove();$("s14back").style.visibility="";return s0.apply(this,a)};
 const w0=seiteWeg14;seiteWeg14=function(){const g=$("gx18");if(g)g.remove();$("s14back").style.visibility="";w0()};
 // Kommt man aus einer Einstellung zurück, geht es an derselben Stelle weiter.
 const p0=page;page=function(n){const r=p0(n),f=nach18;if(f&&!f.da.includes(n)){nach18=null;setTimeout(()=>{if(priv)f.los()},420)}return r}}
const wahl18=(k,...l)=>gruppe14(...l.map(([v,t,s])=>nkWahl(t,s,g18[k]===v,()=>{g18[k]=v}))),h18=t=>neu14("h2","",t);
const an18=(k,i,t,s)=>schalt17(i,t,s,g18[k]!==false,c=>{g18[k]=c.checked});
const hin18=(da,f,n)=>()=>{anw18();ende18();home();tab("settings");f();nach18={da,los:()=>g18Seite(n)}};
function ende18(){rgEnde16()}
// Eingeschaltet wird, was angehakt ist. Abgewählte Zeilen bleiben, wie sie sind: So schaltet die Einrichtung nie etwas ohne Passwort aus.
function anw18(){
  if(!me.hs){const alt={};for(const k of Object.keys(HS17))alt[k]=me[k]===undefined?null:me[k];me.hs={alt}}
  const G={spuren:["decoy","jitter","readReceipts","typing","disguise","blockUnknown"],geraet:["lockAfter","idleLock","hideMsgs","preview","noSuggest","newDevWarn"]},S={decoy:"decoy",jitter:"jitter",readReceipts:"lese",typing:"lese",disguise:"disguise",blockUnknown:"block",lockAfter:"sperr",idleLock:"sperr",hideMsgs:"verd",preview:"verd",noSuggest:"wort",newDevWarn:"warn"};
  for(const t of g18.fertig||[])for(const k of G[t]||[])if(g18[S[k]]!==false)me[k]=HS17[k];
  if((g18.fertig||[]).includes("loeschen")){if(g18.ttl!==undefined)me.defTtl=g18.ttl;if(g18.tage!==undefined&&g18.tage!==String(setting("keepDays"))){me.keepDays=g18.tage;cleanOld().catch(()=>{})}}
  if(!Object.entries(HS17).some(([k,v])=>String(k==="idleLock"?me.idleLock||"0":setting(k)??false)===String(v)&&me[k]!==undefined))delete me.hs;
  hsGilt();
}
function start18(){
  let hoch=true;const d=neu14("div","me151 rg16");
  d.append(neu14("h1","tt14 gross14",_T("Wie möchtest du starten?")),neu14("p","sub14",_T("Deine Nachrichten sind immer Ende-zu-Ende verschlüsselt. Diese Wahl kannst du jederzeit ändern.")),
    gruppe14(nkWahl(_T("Standard"),_T("Ausgewogene Einstellungen und ein kurzer Rundgang"),false,()=>{hoch=false}),nkWahl(_T("Höchster Schutz"),_T("So wenige Spuren wie möglich, in sechs Schritten"),true,()=>{hoch=true})),
    h18(_T("Das ändert sich mit dem höchsten Schutz")),gruppe14(zeile14("eyeoff",_T("Weniger Spuren"),_T("Der Server erkennt schwerer, wann du schreibst")),zeile14("lock",_T("Strengere Sperre"),_T("Die App sperrt sich, sobald du sie verlässt")),zeile14("info",_T("Weniger Komfort"),_T("Du entsperrst häufiger und siehst keine Vorschau"))));
  seite14("",_T("Weiter"),()=>hoch?g18Los():rundgang16(0),null,d);$("seite14").setAttribute("aria-label",_T("Wie möchtest du starten?"));$("s14back").style.visibility="hidden";
}
function g18Los(){g18={fertig:[],pin:(me.q&&me.q.mode)==="pin"?"pin":"pw",ttl:String(setting("defTtl")),tage:String(setting("keepDays"))};g18Seite(0)}
const G18=[
 ["spuren",()=>_T("Weniger Spuren beim Schreiben"),()=>_T("Alles ist bereits eingeschaltet. Was du nicht möchtest, schaltest du hier aus."),()=>[gruppe14(
   an18("decoy","maske",_T("Tarn-Nachrichten"),_T("Leere Nachrichten, die der Server nicht von echten unterscheiden kann. Nur bei geöffneter App.")),an18("jitter","timer",_T("Zufällig verzögern"),_T("Sendet 0,3 bis 3 Sekunden später. Der genaue Zeitpunkt bleibt verborgen.")),
   an18("lese","check",_T("Keine Lesebestätigungen"),_T("Auch „Schreibt gerade“ bleibt aus.")),an18("disguise","mic",_T("Stimme verstellen"),_T("Verändert deine Stimme in Sprachnachrichten.")),an18("block","ban",_T("Unbekannte blockieren"),_T("Dich erreicht nur, wen du selbst als Kontakt hinzufügst.")))]],
 ["geraet",()=>_T("Schutz auf diesem Gerät"),()=>_T("Für den Fall, dass jemand dein Gerät in die Hand bekommt."),()=>[gruppe14(
   an18("sperr","lock",_T("Sofort sperren"),_T("Beim Verlassen der App und nach 1 Minute Inaktivität.")),an18("verd","eyeoff",_T("Nachrichten verdecken"),_T("Unscharf, bis du sie gedrückt hältst. Keine Vorschau in der Chatliste.")),
   an18("wort","text",_T("Ohne Wortvorschläge"),_T("Keine Autokorrektur und keine Vorschläge beim Schreiben.")),an18("warn","phone",_T("Warnung bei neuem Gerät"),_T("Meldet dir, wenn deine ID auf einem anderen Gerät angemeldet wird."))),
   h18(_T("Entsperren")),wahl18("pin",["pw",_T("Nur mit Passwort"),_T("Empfohlen. Am schwersten zu erraten")],["pin",_T("Mit PIN"),_T("Schneller, aber schwächer als das Passwort")])]],
 ["loeschen",()=>_T("Nachrichten automatisch löschen"),()=>_T("Was gelöscht ist, kann niemand mehr lesen, auch du nicht. Darum entscheidest du hier selbst."),()=>[
   h18(_T("Auf beiden Geräten")),wahl18("ttl",["0",_T("Aus"),_T("Nachrichten bleiben erhalten")],["86400",_T("Nach 1 Tag"),_T("Empfohlen")],["3600",_T("Nach 1 Stunde"),_T("Für besonders vertrauliche Gespräche")]),
   h18(_T("Verlauf auf diesem Gerät")),wahl18("tage",["0",_T("Nie"),_T("Der Verlauf bleibt erhalten")],["7",_T("Nach 7 Tagen"),_T("Empfohlen")],["1",_T("Nach 1 Tag"),_T("Es bleibt fast nichts zurück")])]],
 ["selbst",()=>_T("Das liegt in deiner Hand"),()=>_T("Diese Spuren entstehen außerhalb der App. Sie kann sie nicht für dich verhindern."),()=>[gruppe14(
   zeile14("globe",_T("VPN verwenden"),_T("Verbirgt deine IP-Adresse vor unserem Vermittler. Dafür sieht sie der VPN-Anbieter.")),zeile14("bell",_T("Keine Benachrichtigungen"),_T("Sonst erfahren Apple oder Google, wann dein Gerät eine Nachricht meldet.")),
   zeile14("user",_T("Keinen echten Namen verwenden"),_T("Name und Bild sehen nur deine Kontakte."),hin18(["account"],()=>{page("account");editOpen("myname")},3),{w:_T("Ändern")}),zeile14("id",_T("ID nur persönlich weitergeben"),_T("Eine öffentlich geteilte ID lässt sich dir zuordnen.")),
   zeile14("phone",_T("Gerät aktuell halten"),_T("Mit Updates und einer sicheren Bildschirmsperre.")))]],
 ["notfall",()=>_T("Schutz im Notfall"),()=>_T("Diese Funktionen können Daten endgültig löschen. Darum richtest du sie selbst ein."),()=>[h18(_T("Jetzt möglich")),gruppe14(
   zeile14("flamme",_T("Notfall-Code"),_T("Löscht alles, statt zu entsperren"),hin18(["notfall"],()=>{page("notfall");$("panicbox").open=true;setTimeout(()=>zeigStelle($("panicbox")),380)},4),{w:me.panicOn?_T("An"):_T("Aus")}),
   zeile14("alarm",_T("Fehlversuche"),_T("Löscht alles nach 10 oder 20 falschen Passwörtern"),hin18(["notfall"],()=>{page("notfall");setTimeout(()=>fpSeite(),380)},4),{w:me.wipeAt>0?_T("An"):_T("Aus")})),
   h18(_T("Sobald du Kontakte hast")),gruppe14(zeile14("users",_T("Notfall-Kontakte"),_T("Löschen deine ID mit einer Nachricht")),zeile14("sos",_T("Stiller Hilferuf"),_T("Ein eigener Code statt Passwort oder PIN, der Hilfe ruft"))),nkA(_T("Die App erinnert dich daran, sobald dein erster Kontakt verifiziert ist."))]],
 ["sichern",()=>_T("ID sichern und Kontakte verifizieren"),()=>_T("Damit du deine ID behältst und wirklich mit der richtigen Person schreibst."),()=>[gruppe14(
   zeile14("save",_T("ID sichern"),_T("Ohne Sicherung ist deine ID bei Verlust des Geräts weg. Chats sind nicht enthalten."),hin18(["sichern"],()=>page("sichern"),5),{w:me.bk?_T("Erstellt"):_T("Jetzt")})),
   h18(_T("So verwahrst du die Sicherung")),gruppe14(zeile14("box",_T("Datei und Code getrennt"),_T("Zum Beispiel Datei auf einem USB-Stick, Code auf Papier"))),
   h18(_T("Bei jedem neuen Kontakt")),gruppe14(zeile14("qr",_T("Am besten persönlich verifizieren"),_T("Trefft euch und scannt gegenseitig den QR-Code")))]]];
function g18Seite(n){
  if(n>=G18.length)return g18Fertig();
  const [k,t,p,f]=G18[n],d=neu14("div","me151 rg16"),b=neu14("div","bar16");b.setAttribute("role","img");b.setAttribute("aria-label",_T("Seite ")+(n+1)+_T(" von ")+G18.length);for(let i=0;i<G18.length;i++)b.append(neu14("i",i<=n?"an":""));
  d.append(b,neu14("h1","tt14 gross14",t()),neu14("p","sub14",p()),...f());
  seite14("",_T("Weiter"),()=>{if(!g18.fertig.includes(k))g18.fertig.push(k);anw18();g18Seite(n+1)},()=>n?g18Seite(n-1):me.g18?ende18():start18(),d);$("seite14").setAttribute("aria-label",t());
  const u=neu14("button","",_T("Überspringen"));u.type="button";u.id="gx18";u.onclick=()=>g18Seite(n+1);$("seite14").firstElementChild.append(u);
}
function g18Fertig(){
  me.g18=1;me.er18=(me.nk||[]).length?0:1;save();flushSave();const z=[],voll=!!me.hs&&hsVoll();
  if(!me.bk)z.push(zeile14("save",_T("ID sichern"),"",hin18(["sichern"],()=>page("sichern"),6),{w:_T("Jetzt")}));
  if(!me.panicOn)z.push(zeile14("flamme",_T("Notfall-Code"),"",hin18(["notfall"],()=>{page("notfall");$("panicbox").open=true;setTimeout(()=>zeigStelle($("panicbox")),380)},6),{w:_T("Jetzt")}));
  if(g18.pin==="pin"&&(me.q&&me.q.mode)!=="pin")z.push(zeile14("key",_T("PIN festlegen"),"",hin18(["security"],()=>{page("security");setTimeout(()=>{const q=$("qmode");q.value="pin";q.dispatchEvent(new Event("change",{bubbles:true}));syncPicks();zeigStelle(q.closest(".row"))},380)},6),{w:_T("Jetzt")}));
  const d=neu14("div","me151 rg16");
  d.append(neu14("h1","tt14 gross14",voll?_T("Höchster Schutz ist eingerichtet"):_T("Einrichtung abgeschlossen")),neu14("p","sub14",_T("Du findest alles unter Einstellungen, Sicherheit.")),...(z.length?[h18(_T("Noch offen")),gruppe14(...z)]:[]),
    h18(_T("Das bleibt trotzdem sichtbar")),gruppe14(zeile14("eye",_T("Für den Vermittler"),_T("Deine IP-Adresse oder die deines VPN, Uhrzeit und ungefähre Größe")),zeile14("server",_T("Für den Server"),_T("Briefkasten, Uhrzeit und ungefähre Größe, aber keine IP-Adresse und kein Absender")),zeile14("users",_T("Für deine Kontakte"),_T("Was du schreibst. Sie können es abfotografieren oder weitergeben"))),
    nkA(_T("Keine App kann alle Spuren verhindern. Eine unabhängige Prüfung dieser App steht noch aus.")));
  seite14("",_T("Zu den Chats"),()=>{ende18();home();tab("chats")},null,d);$("s14back").style.visibility="hidden";
}
{const r=zeile14("schildh",_T("Höchsten Schutz einrichten"),_T("In sechs Schritten"),()=>g18Los());$("rg16g").append(r)}
// Erinnerung an den Notfallschutz, sobald der erste Kontakt gegenseitig verifiziert ist.
setInterval(()=>{
  if(!me||!priv||!me.er18||document.hidden||picking||!$("fen14").hidden||!$("seite14").hidden||!$("confirm").hidden||$("home").hidden||curTab()!=="chats"||!konten17().some(id=>gut16(id)&&!isSup(id)))return;
  me.er18=0;save();if((me.nk||[]).length)return;
  fenster14(_T("Notfallschutz einrichten?"),null,nkA(_T("Dein erster Kontakt ist verifiziert. Jetzt kannst du festlegen, wer bei Verlust deines Geräts deine ID löschen darf und wer deinen Hilferuf bekommt.")),knopf16(_T("Jetzt ansehen"),"nka16",()=>{fensterZu14();tab("settings");page("notfall")}),knopf16(_T("Später"),"nkz16",()=>fensterZu14()));
},4000);
// ---------- Erklärseiten zum Notfallschutz ----------
const ER18={
 nk:["users",()=>_T("Notfall-Kontakte"),()=>_T("Löschen deine ID mit einer Nachricht"),()=>[[_T("Kontakt auswählen"),_T("Du wählst eine Person, die du verifiziert hast. Sie muss zustimmen.")],[_T("Code weitergeben"),_T("Die App erstellt einen Code aus drei Wörtern. Gib ihn persönlich weiter.")],[_T("Im Notfall"),_T("Die Person gibt den Code in eurem Chat unter „Notfall-Code eingeben“ ein.")],[_T("Danach"),_T("Deine ID wird auf dem Server gelöscht. Dein Gerät löscht alle Daten der App, sobald sie dort mit Internetverbindung startet.")]],()=>nkSeite(),()=>(me.nk||[]).length>0],
 code:["flamme",()=>_T("Notfall-Code"),()=>_T("Löscht alles, statt zu entsperren"),()=>[[_T("Code festlegen"),_T("Du wählst einen eigenen Code ab 6 Zeichen. Er muss anders sein als dein Passwort.")],[_T("Im Notfall"),_T("Du gibst ihn auf dem Sperrbildschirm statt deines Passworts ein.")],[_T("Danach"),_T("Die App löscht sofort alle Daten auf diesem Gerät und sieht aus wie neu installiert. Das ist endgültig.")]],()=>{page("notfall");$("panicbox").open=true;setTimeout(()=>zeigStelle($("panicbox")),380)},()=>!!me.panicOn],
 hr:["sos",()=>_T("Stiller Hilferuf"),()=>_T("Eine falsche PIN, die Hilfe ruft"),()=>[[_T("Hilfe-Code festlegen"),_T("Du wählst einen eigenen Code. Entsperrst du mit PIN, nimm nur Ziffern.")],[_T("Personen und Nachricht wählen"),_T("Bis zu fünf Kontakte bekommen deine Nachricht.")],[_T("Im Notfall"),_T("Du gibst den Hilfe-Code auf dem Sperrbildschirm ein. Es sieht aus wie eine falsche Eingabe, die App bleibt gesperrt.")],[_T("Danach"),_T("Deine Kontakte werden benachrichtigt. Dein Standort wird nicht gesendet.")]],()=>hrSeite(),()=>!!me.hr],
 fp:["alarm",()=>_T("Fehlversuche"),()=>_T("Löscht alles nach zu vielen falschen Passwörtern"),()=>[[_T("Anzahl wählen"),_T("Du entscheidest dich für 10 oder 20 Fehlversuche.")],[_T("Im Notfall"),_T("Jemand probiert Passwörter oder PINs durch. Die App zählt jeden Versuch, auch ohne Internet.")],[_T("Danach"),_T("Die App löscht alle Daten auf diesem Gerät. Deine ID bleibt auf dem Server, mit einer Sicherung kannst du sie weiter verwenden.")]],()=>fpSeite(),()=>me.wipeAt>0],
 ng:["phone",()=>_T("Warnung bei neuem Gerät"),()=>_T("Meldet dir, wenn deine ID auf einem anderen Gerät angemeldet wird."),()=>[[_T("Einschalten"),_T("Danach prüft die App, ob sie noch das angemeldete Gerät ist.")],[_T("Im Notfall"),_T("Jemand hat deine Sicherung, den Code dazu und dein Passwort und meldet deine ID auf einem anderen Gerät an.")],[_T("Danach"),_T("Die App zeigt dir eine Warnung, und du kannst handeln.")]],()=>{me.newDevWarn=true;save();for(const x of document.querySelectorAll('[data-set="newDevWarn"]'))x.checked=true;ui17();page("notfall");done(_T("Warnung ist eingeschaltet."))},()=>!!setting("newDevWarn")]};
const GUT18={nk:()=>[_T("Das Löschen ist endgültig. Auch eine Sicherung hilft danach nicht mehr."),_T("Du kannst einstellen, dass zwei Kontakte zusammen nötig sind.")],code:()=>[_T("Es kommt keine Nachfrage. Das Löschen lässt sich nicht rückgängig machen.")],hr:()=>[_T("Der Hilferuf braucht eine Internetverbindung."),_T("Bei Lebensgefahr ruf die 110 oder 112.")],fp:()=>[_T("Funktioniert auch ohne Internet."),_T("Deine Chats sind danach gelöscht, auch mit einer Sicherung.")],ng:()=>[_T("Die Prüfung braucht eine Internetverbindung.")]};
function er18(k,zurueck){
  const [ico,t,p,s,go,an]=ER18[k],d=neu14("div","me151 er18"),l=neu14("ol");d.append(neu14("p","sub14",p()));
  s().forEach(([a,b],i)=>{const e=neu14("li"),x=neu14("div");x.append(neu14("b","",a),neu14("small","",b));e.append(neu14("i","",String(i+1)),x);l.append(e)});d.append(l,neu14("h2","",_T("Gut zu wissen")),...GUT18[k]().map(x=>nkA(x)));
  seite14(t(),an()?_T("Einstellungen öffnen"):_T("Jetzt einrichten"),()=>{seiteWeg14();if(curTab()!=="settings")tab("settings");if(k!=="code"&&k!=="ng"&&curPage()!=="notfall")page("notfall");go()},zurueck||seiteWeg14,d);
}
for(const [id,k] of [["nk16","nk"],["hr16","hr"],["fp16","fp"]]){const f=$(id).onclick;$(id).onclick=()=>ER18[k][5]()?f():er18(k)}
// ---------- Seite „Eingebauter Schutz“ ----------
function schutz18(){
  const imm=(i,t,s)=>{const z=zeile14(i,t,s),e=neu14("em","gut");e.innerHTML=icon("check");e.setAttribute("aria-label",_T("Immer an"));e.setAttribute("role","img");z.append(e);return z},auf=(i,t,w,f)=>zeile14(i,t,"",f,{w}),d=$("sch18"),k=neu14("div","kopf18"),ki=neu14("i");
  ki.innerHTML=icon("schildh");k.append(ki,neu14("b","tt14",_T("9 Schutzfunktionen")),neu14("p","",_T("Immer eingeschaltet. Du musst nichts einstellen.")));
  d.replaceChildren(k,neu14("h2","",_T("Deine Nachrichten")),gruppe14(
    imm("lock",_T("Ende-zu-Ende verschlüsselt"),_T("Nur du und dein Kontakt können die Nachrichten lesen, auch wir nicht.")),imm("key",_T("Neuer Schlüssel für jede Nachricht"),_T("Ein gestohlener Schlüssel öffnet keine alten Nachrichten.")),
    imm("schildh",_T("Quantenschutz"),_T("Zusätzliche Verschlüsselung, die auch künftigen Quantencomputern standhalten soll.")),imm("photo",_T("Fotos und Videos ohne Metadaten"),_T("Ort, Gerät und Aufnahmezeit werden vor dem Senden entfernt."))),
  neu14("h2","",_T("Wer du bist")),gruppe14(imm("id",_T("Keine Telefonnummer, keine E-Mail"),_T("Du bekommst eine zufällige ID.")),imm("maske",_T("Kein Absender auf dem Server"),_T("Der Server sieht nicht, wer eine Nachricht geschickt hat.")),
    imm("server",_T("Zwei Server"),_T("Einer sieht deine IP-Adresse, der andere deinen Briefkasten. Beide betreiben zurzeit wir selbst."))),
  neu14("h2","",_T("Die App selbst")),gruppe14(imm("db",_T("Verschlüsselt auf dem Gerät"),_T("Chats und Kontakte lassen sich nur mit deinem Passwort öffnen.")),imm("doc",_T("Signierte Updates"),_T("Die App nimmt nur Updates an, die wir unterschrieben haben.")))
  ,neu14("h2","",_T("Das kannst du zusätzlich einschalten")),gruppe14(auf("schildh",_T("Höchster Schutz"),me.hs?hsVoll()?_T("An"):_T("Angepasst"):_T("Aus"),()=>{page("security");hsSeite()}),auf("users",_T("Kontakte verifizieren"),"",()=>page("secstat")),auf("eyeoff",_T("Privatsphäre"),"",()=>page("privacy")),auf("maske",_T("Gegen Mitleser am Server"),setting("decoy")||setting("jitter")?_T("An"):_T("Aus"),()=>page("expert")))
  ,neu14("h2","",_T("So funktioniert der Notfallschutz")),gruppe14(...["nk","code","hr","fp","ng"].map(k=>zeile14(ER18[k][0],ER18[k][1](),ER18[k][2](),()=>er18(k),{w:ER18[k][5]()?_T("An"):_T("Aus")})))
  ,neu14("h2","",_T("Was keine App verhindern kann")),gruppe14(zeile14("photo",_T("Abfotografieren und Weitergeben"),_T("Dein Kontakt sieht, was du schreibst, und kann es festhalten.")),zeile14("alarm",_T("Schadsoftware auf dem Gerät"),_T("Wer dein Gerät beherrscht, kann mitlesen. Halte es aktuell.")),zeile14("globe",_T("Dass du die App benutzt"),_T("Dein Internetanbieter kann sehen, dass du unseren Vermittler erreichst, aber nicht, was du sendest."))));
}
{const p0=page;page=function(n){if(n==="schutz"&&me)schutz18();return p0(n)}}
// ---------- Suche in den Einstellungen: neue Ziele ----------
{const s0=suchListe;suchListe=function(){const r=s0(),z=(t,ort,w,ico,go)=>r.push({t,ort,w:(w+" "+t).toLowerCase(),ico:icon(ico),go});
  z(_T("Blockierte Kontakte"),_T("Privatsphäre"),_T("blockiert sperren entsperren aufheben"),"ban",()=>{page("privacy");setTimeout(()=>zeigStelle($("blockedwrap")),380)});
  z(_T("Schutz von Kindern"),_T("Rechtliches"),_T("Kinder Jugendschutz Mindestalter melden"),"doc",()=>page("legal"));
  for(const k of Object.keys(ER18))if(!r.some(x=>x.t===ER18[k][1]()))z(ER18[k][1](),_T("Eingebauter Schutz"),ER18[k][2](),ER18[k][0],()=>{page("schutz");er18(k)});
  return r}}
