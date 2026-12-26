// ---------- Version 1.5.1: Melden auf einer Seite, für Personen, Gruppen und einzelne Nachrichten ----------
// Mitgeschickt wird nur, was hier steht: Grund, eigener Text, bei Gruppen Name und Kennung, und Nachrichten nur auf Wunsch.
const zitat151=r=>{const t=String(r.text||"");return t.startsWith(DATEI)?"[Datei]":t.startsWith(VIDEO)?"[Video]":t.startsWith(PHOTO)?"[Foto]":t.startsWith(VOICE)?"[Sprachnachricht]":t.startsWith("\u0000")?"[Andere Nachricht]":t.slice(0,600)};
const zeit151=r=>new Date(atOf(r)).toLocaleString("de-DE",{dateStyle:"short",timeStyle:"short"});
function melden151({id,rec,gruppe}){
  const c=open;if(!c)return;const g=c.gid&&me.groups[c.gid];if(gruppe&&!g)return;
  const ziel=gruppe?g.members[0]:id,schon=!gruppe&&!!(me.blocked||{})[id];let grund="";
  const kopf=neu14("div","mk151"),av=neu14("span","avatar"),n=neu14("div");paint(av,gruppe?c.gid:id);
  n.append(neu14("b","tt14",gruppe?g.name:who(id)),neu14("small","",gruppe?_T("Gruppe"):g?_T("Aus der Gruppe „")+g.name+"“":id));kopf.append(av,n);
  const rows=[["spam",_T("Spam oder Werbung")],["harass",_T("Belästigung oder Drohung")],["child",_T("Gefährdung von Kindern")],["illegal",_T("Andere illegale Inhalte")],["scam",_T("Betrug")],["other",_T("Etwas anderes")]].map(([k,t])=>{
    const b=neu14("button","z14 gr151");b.type="button";b.dataset.grund=k;b.setAttribute("aria-pressed","false");b.append(neu14("span","",t));b.insertAdjacentHTML("beforeend",icon("check"));
    b.onclick=()=>{grund=k;for(const x of rows)x.setAttribute("aria-pressed",String(x===b));$("s14go").disabled=false};return b});
  const schalter=(ico,t,sub,an)=>{const l=neu14("label","z14"),i=neu14("i"),x=neu14("span","",t),sw=neu14("input");i.innerHTML=icon(ico);x.append(neu14("small","",sub));sw.type="checkbox";sw.setAttribute("role","switch");sw.checked=an;l.append(i,x,sw);return [l,sw]};
  const text=neu14("textarea");text.maxLength=1000;text.placeholder=_T("Was ist passiert? (freiwillig)");
  const [l1,s1]=schalter("chat",_T("Letzte 10 Nachrichten mitschicken"),_T("Als Beweis. Fotos nur als Platzhalter."),false);
  const [l2,s2]=gruppe?schalter("exit",_T("Gruppe danach verlassen"),_T("Die anderen sehen, dass du gegangen bist"),false):schalter("ban",_T("Auch blockieren"),_T("Du bekommst von dieser ID nichts mehr"),!schon);
  const zeilen=[...(rec?[]:[l1]),...(schon?[]:[l2])],in_=neu14("div","me151");
  in_.append(kopf,neu14("h2","",_T("Was stimmt nicht?")),gruppe14(...rows),...(rec?[neu14("h2","",_T("Diese Nachricht geht mit")),neu14("p","zi151",zitat151(rec))]:[]),neu14("h2","",_T("Mehr dazu")),text,...(zeilen.length?[gruppe14(...zeilen)]:[]),
    neu14("p","still14",_T("Die Meldung geht an uns, nicht an die andere Seite. Was du mitschickst, können wir lesen. Deine übrigen Chats nicht.")));
  seite14(_T("Melden"),_T("Meldung senden"),async()=>{
    if(!grund)return;$("s14go").disabled=true;
    try{
      const zeile=r=>zeit151(r)+" "+(r.mine?"Ich":r.peer||id)+": "+zitat151(r),ev=rec?zeile(rec):s1.checked?(await chatMsgs(c.id)).slice(-10).map(zeile).join("\n"):"";
      await api("report_user",{...auth(),p_target:await serverId(ziel),p_target_id:gruppe?c.gid:id,p_reason:grund,p_text:((g?"[Gruppe „"+g.name+"“ "+c.gid+"] ":"")+text.value.trim()).trim(),p_evidence:ev.slice(0,8000)});
      if(in_.isConnected)seiteWeg14();
      if(!gruppe&&!schon&&s2.checked)setBlock(id,true);
      if(open){gate();if(!$("info").hidden)fillInfo()}
      done(_T("Danke, die Meldung ist angekommen."));if(gruppe&&s2.checked&&open===c)$("leave").onclick();
    }catch(err){if(in_.isConnected)$("s14go").disabled=false;fail(err)}
  },null,in_);
  $("s14go").disabled=true;
}
$("mrep151").onclick=()=>{const el=selected,c=open;if(!el||!el.rec||!c)return;const r=el.rec;closeSheet();melden151({id:r.peer||c.id,rec:r})};
$("grep151").onclick=()=>melden151({gruppe:true});
{const f=fillInfo;fillInfo=function(){f();const g=open&&open.gid&&me.groups[open.gid];$("grep151").hidden=!g||g.members[0]===me.id}}
// Nutzungsregeln und Datenschutz schon vor dem Anlegen einer ID lesen
for(const b of document.querySelectorAll("[data-recht]"))b.onclick=()=>{
  const d=document.querySelectorAll('[data-page="legal"] details.fold')[Number(b.dataset.recht)],k=neu14("div","rt151");
  k.append(...[...d.querySelectorAll(".pad>p")].map(p=>p.cloneNode(true)));seite14(d.querySelector("summary span").textContent,_T("Verstanden"),()=>seiteWeg14(),null,k)};
