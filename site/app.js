(function(){
"use strict";
/* Every node on this page is built with createElement and textContent. There is
   no innerHTML here and the CSP's Trusted Types rule means there cannot be. */
const $=id=>document.getElementById(id);
const DATA=JSON.parse($("data").textContent), DISPATCH=JSON.parse($("dispatch").textContent);
const still=matchMedia("(prefers-reduced-motion:reduce)").matches;
const MONTHS=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
const MINUS="\u2212";

function el(tag,cls,...kids){
  const e=document.createElement(tag);
  if(cls) e.className=cls;
  kids.flat().forEach(k=>{ if(k!=null&&k!==false) e.append(k); });
  return e;
}
function vars(e,o){ for(const k in o) e.style.setProperty(k,o[k]); return e; }
function on(e,f){ e.addEventListener("click",f); return e; }
function button(cls,...kids){ const b=el("button",cls,...kids); b.type="button"; return b; }
/* The two kinds of markup the data may carry: <b> and an https link. Anything
   else is printed as the text it is. */
function rich(e,s){
  const re=/<b>([^<]*)<\/b>|<a href="(https:\/\/[^"\s]+)"[^>]*>([^<]*)<\/a>/g; let at=0,m;
  while((m=re.exec(s))){
    e.append(s.slice(at,m.index)); at=re.lastIndex;
    if(m[2]){ const a=el("a",null,m[3]); a.href=m[2]; a.target="_blank"; a.rel="noopener noreferrer"; e.append(a); }
    else e.append(el("b",null,m[1]));
  }
  e.append(s.slice(at)); return e;
}
const pct=v=>(v>0?"+":v<0?MINUS:"")+Math.abs(v).toFixed(2)+"%";
const tone=v=>v>0?"pos":v<0?"neg":"";
const lead=s=>/^\+/.test(s)?"pos":/^[-\u2212]/.test(s)?"neg":"";
const minus=s=>String(s).replace(/^-(?=\d)/,MINUS);
const heatOf=g=>({A:"var(--up)",B:"var(--warn)",C:"var(--accent)"})[g.charAt(0)]||"var(--down)";
const STATE={pass:["Pass","var(--up)"],warn:["Watch","var(--warn)"],fail:["Breach","var(--down)"]};
const plainKey=k=>k.replace(/^Dial \d+ · /,"");
function grade(g){ return vars(el("div","grade",g),{"--g":heatOf(g)}); }
function tiles(id,arr,signed){
  arr.forEach(x=>$(id).append(el("div","tile",el("div","k",x.k),el("div","v "+(signed?lead(x.v):""),minus(x.v)),el("div","m",x.m))));
}
function toggles(host,labels,pick){
  const bs=labels.map((L,i)=>on(button(null,L),()=>{ bs.forEach((b,j)=>b.setAttribute("aria-pressed",j===i)); pick(i); }));
  bs.forEach((b,i)=>b.setAttribute("aria-pressed",i===0)); $(host).append(...bs); pick(0);
}

/* ---- weeks get a dated address, so a card can be linked to ---- */
const WEEKS=DATA.reports;
WEEKS.forEach(r=>{
  const m=/([A-Z][a-z]{2}) (\d+), (\d{4})$/.exec(r.weekLabel);
  r.slug=m?m[3]+"-"+String(MONTHS.indexOf(m[1])+1).padStart(2,"0")+"-"+m[2].padStart(2,"0"):r.w;
});
const LATEST=Math.max(0,WEEKS.findIndex(r=>r.now));

/* ---- masthead and tape ---- */
$("asof").textContent=DATA.asOf;
(function(){
  const line=()=>[
    ...DATA.positions.filter(p=>p.r!=null).map(p=>el("span",null,p.t+" ",el("span",tone(p.r),pct(p.r))," ",el("i",null,p.w.toFixed(1)+"%"))),
    ...DATA.returns.map(r=>el("span",null,r.k.replace(/^Return · /,"")+" ",el("span",tone(r.v),pct(r.v))))];
  $("tapetrack").append(...line(),...line());
  on($("tapebtn"),()=>{ const p=$("tape").classList.toggle("paused"); $("tapebtn").textContent=p?"Play":"Pause"; $("tapebtn").setAttribute("aria-pressed",p); });
})();

/* ---- the book ---- */
(function(){
  const r=WEEKS[LATEST], g=grade(r.grade); g.classList.add("hit");
  $("lead").append(g,el("div",null,el("p","wk",r.weekLabel),el("p","sc",r.score!=null?r.score.toFixed(1)+" out of 100":"Graded"),
    on(button("btn","Read the after-action"),()=>go("record"))));
  DATA.returns.forEach(s=>$("heads").append(el("div",null,el("div","k",s.k.replace(/^Return · /,"")),el("div","v "+tone(s.v),pct(s.v)),el("div","m",s.m))));
})();
(function(){
  const T=(DATA.theses||{}).rows||{};
  /* the bar runs to 50% of net asset value, so the 25 and 35 marks sit at half and seven tenths */
  DATA.positions.forEach((p,i)=>{
    const kind={wheel:"w",dir:"o",cash:"c"}[p.s]||"c";
    const bar=el("span","bar",vars(el("i",kind),{"--w":Math.min(100,p.w*2)+"%"}));
    const cells=[el("span","t",p.t),bar,el("span","n",p.w.toFixed(1)+"%"),
      p.r==null?el("span","n",""):el("span","n "+tone(p.r),pct(p.r))];
    const t=T[p.t];
    if(!t){ $("holds").append(el("div","hold flat",...cells,el("span"))); return; }
    const d=el("details","hold",el("summary",null,...cells,el("span","x")),
      el("div","in",el("div",null,el("h3",null,t.role),el("p",null,t.case)),
        el("div",null,el("h3",null,"Carry"),el("p",null,t.carry)),el("div",null,el("h3",null,"What ends it"),el("p",null,t.exit))));
    d.open=i===0; $("holds").append(d);
  });
  on($("holdall"),()=>{
    const ds=[...$("holds").querySelectorAll("details")], open=ds.some(d=>!d.open);
    ds.forEach(d=>{d.open=open;}); $("holdall").textContent=open?"Close every case":"Open every case";
  });
})();

/* ---- the weekly card ---- */
let week=-1;
function axes(list){
  return el("div","axes",list.map(x=>el("div","axis",el("div",null,x.k,el("b",null,x.pts.toFixed(1)+" / "+x.max)),
    el("span","bar",vars(el("i"),{"--w":Math.max(0,Math.min(100,x.score))+"%","--g":x.score>=70?"var(--up)":x.score<40?"var(--down)":"var(--warn)"})))));
}
function fact(k,v,c){ return el("div",null,el("dt",null,k),el("dd",c,v)); }
function showWeek(i){
  if(!WEEKS[i]||i===week) return; week=i;
  const r=WEEKS[i], facts=[fact("Return",pct(r.weekRet),tone(r.weekRet))];
  if(r.score!=null) facts.push(fact("Score",r.score.toFixed(1)));
  if(r.writtenYield!=null) facts.push(fact("Written yield",r.writtenYield.toFixed(2)+"%"));
  if(r.earnedYield!=null) facts.push(fact("Earned yield",pct(r.earnedYield),tone(r.earnedYield)));
  const g=grade(r.grade); g.classList.add("hit");
  const list=(c,h,a)=>a&&a.length?el("div",c,el("h3",null,h),el("ul",null,a.map(x=>el("li",null,x)))):null;
  $("card").replaceChildren(
    el("div","card-top",el("p","wkname",r.weekLabel,r.recon?el("span","badge","Rebuilt from the trade record, not graded live"):null),g,el("dl","facts",facts)),
    r.components?axes(r.components):"",
    el("div","dials",r.dials.map(d=>{
      const s=STATE[d.state]||[d.state,"var(--faint)"];
      return el("div","dial",el("div","dk",plainKey(d.key),vars(el("span","state",s[0]),{"--g":s[1]})),el("div","dv",d.value),d.rule.split(" · ").map(x=>el("p",null,x)));
    })),
    el("div","trio",list("good","What worked",r.wins),list("bad","What to watch",r.watch),list("todo","Next",r.next)),
    el("div","assess",el("p",null,r.note),r.basis?el("p",null,r.basis):null));
  [...$("heat").children].forEach((b,j)=>{ b.setAttribute("aria-pressed",j===i); b.tabIndex=j===i?0:-1; });
  $("wkprev").disabled=i===0; $("wknext").disabled=i===WEEKS.length-1; $("wknow").disabled=i===LATEST;
}
function openWeek(i,stay){
  if(!WEEKS[i]) return;
  history.replaceState(null,"","#record"+(i===LATEST?"":"/"+WEEKS[i].slug)); showWeek(i);
  if(!stay){ $("s-week").scrollIntoView(); $("rch").focus({preventScroll:true}); }
}
(function(){
  const max=Math.max(...WEEKS.map(r=>Math.abs(r.weekRet)))||1;
  WEEKS.forEach((r,i)=>{
    const a=(.10+.5*Math.min(1,Math.abs(r.weekRet)/max)).toFixed(3), breach=r.dials.some(d=>d.state==="fail");
    const b=vars(on(button((r.recon?"recon ":"")+(breach?"breach":""),r.w,el("b",null,r.grade),(r.weekRet>=0?"+":MINUS)+Math.abs(r.weekRet).toFixed(1)+"%"),()=>openWeek(i)),
      {"--h":r.weekRet>=0?"rgba(24,176,163,"+a+")":"rgba(255,77,102,"+a+")"});
    b.setAttribute("aria-label",r.weekLabel+", grade "+r.grade.replace(MINUS," minus").replace("+"," plus")+", return "+pct(r.weekRet)+(breach?", limit breached":"")+(r.recon?", rebuilt":""));
    $("heat").append(b);
  });
  $("heat").addEventListener("keydown",e=>{
    const all=[...$("heat").children], at=all.indexOf(document.activeElement); if(at<0) return;
    const cols=all.filter(b=>b.offsetTop===all[0].offsetTop).length;
    const to={ArrowRight:at+1,ArrowLeft:at-1,ArrowDown:at+cols,ArrowUp:at-cols,Home:0,End:all.length-1}[e.key];
    if(to==null||!all[to]) return;
    e.preventDefault(); all.forEach(b=>{b.tabIndex=-1;}); all[to].tabIndex=0; all[to].focus();
  });
  on($("wkprev"),()=>openWeek(week-1,true)); on($("wknext"),()=>openWeek(week+1,true)); on($("wknow"),()=>openWeek(LATEST,true));
  showWeek(LATEST);
})();

/* ---- the rest of the record ---- */
(function(){
  const c=DATA.career, R=DATA.record, Y=DATA.yieldctr, C=DATA.rulecost, a=DATA.annual;
  $("careersub").textContent="Realized record since inception ("+c.sinceLabel+") — every closing execution, deduplicated, wins and losses alike. Filed with the weekly after-action. Figures through "+c.asOfLabel+".";
  tiles("careerstats",c.headline);
  c.buckets.forEach(b=>$("careerbuckets").append(vars(el("div","lineitem",el("h3",null,b.name),
    el("b",null,b.win.toFixed(0)+"% won, "+b.pf.toFixed(2)+" profit factor, "+b.closes.toLocaleString("en-US")+" closes"),el("p",null,b.note)),
    {"--g":{up:"var(--up)",warn:"var(--warn)",down:"var(--down)"}[b.tone]||"var(--bone)"})));
  c.insights.forEach(x=>$("careerinsights").append(el("li",null,x)));
  const led=(id,arr)=>arr.forEach(x=>$(id).append(el("div",null,el("dt",null,x.k),el("dd","v",minus(x.v)),el("dd","m",x.m))));
  led("accolades",R.accolades); led("failures",R.failures); tiles("disc",R.discipline);
  const th=t=>{ const e=el("th",null,t); e.scope="row"; return e; };
  toggles("xtog",["Best","Worst"],i=>$("xtbl").replaceChildren(...(i?R.losses:R.wins).map(x=>el("tr",null,th(x.t),el("td",null,x.d),el("td",null,x.s),el("td","r "+lead(x.v),minus(x.v))))));
  toggles("ntog",["Securities","Event contracts"],i=>{
    $("nth0").textContent=i?"Contract":"Name";
    $("ntbl").replaceChildren(...(i?R.events:R.names).map(x=>el("tr",null,th(x.t),el("td","r",String(x.closes)),el("td","r",x.win+"%"),
      el("td","r",x.pf===null||x.pf>50?"—":x.pf.toFixed(2)),el("td","r pos",x.g.toFixed(1)+"%"),el("td","r neg",x.l.toFixed(1)+"%"))));
  });
  R.notes.forEach(t=>$("recnotes").append(el("li",null,t)));
  $("yctitle").textContent=Y.title; $("ycnote").textContent=Y.note;
  tiles("yieldctr",[{k:"Premium charged",v:Y.written.toFixed(1)+"%",m:"Of net asset value, each contract measured on the day it was sold"},
    {k:"Premium kept",v:(Y.earned>=0?"+":MINUS)+Math.abs(Y.earned).toFixed(1)+"%",m:"What the option legs held once managed to their end"},
    {k:"Share of it kept",v:Y.kept.toFixed(0)+"%",m:"Earned against charged — the rest went back out in management"}],true);
  $("rctitle").textContent=C.title; $("rclede").textContent=C.lede; $("rccaveat").textContent=C.caveat; tiles("rulecost",C.tiles,true);
  if(a){
    const g=grade(a.grade), panel=el("div","tiles"); panel.id="anpanel";
    const spread=el("div","spread",a.spread.map(x=>vars(el("span",null,x.g+" × "+x.n),{"--n":x.n,"--g":heatOf(x.g)})));
    spread.setAttribute("role","img"); spread.setAttribute("aria-label","Weeks by grade: "+a.spread.map(x=>x.n+" "+x.g).join(", "));
    $("annual").append(el("div","card-top",el("p","wkname",a.window),g,el("dl","facts",fact("Return",pct(a.ret),tone(a.ret)),fact("Score",a.score.toFixed(1)))),
      axes(a.components),el("p","sub","The year’s weekly cards by letter."),spread,panel);
    $("annualsec").hidden=false; tiles("anpanel",a.panel);
    $("annual").append(el("details","fold",el("summary",null,"The year in full"),el("div","assess",(a.note||"").split("\n\n").map(p=>el("p",null,p)))),
      el("details","fold",el("summary",null,"How a year is graded"),el("p","note","Four of the five axes are the mean of what the year’s weekly cards scored on that axis, so the annual grade is the record’s own verdicts aggregated rather than a second rubric. Performance is the exception: a year’s return is what compounded, not what the weeks averaged, so it is scored on the figure the curve reports from inception. The weights differ from a weekly card — 30/25/25/10/10 against 40/25/20/10/5 — because a week may be dominated by its return and a year may not.")));
  }
  document.querySelectorAll("#panel-record [data-jump]").forEach(s=>{
    if(s.hidden) return;
    const l=el("a",null,s.dataset.jump); l.href="#record";
    l.addEventListener("click",e=>{ e.preventDefault(); s.scrollIntoView(); const h=s.querySelector("h2"); h.tabIndex=-1; h.focus({preventScroll:true}); });
    $("recjump").append(l);
  });
})();

/* ---- written pages: a heading on the left, the reading on the right ---- */
function blocks(id,arr){
  (arr||[]).forEach(b=>{
    const main=el("div","main");
    (b.p||[]).forEach(x=>main.append(rich(el("p","prose"),x)));
    if(b.ul) main.append(el("ul","points",b.ul.map(x=>rich(el("li"),x))));
    $(id).append(el("section","read",el("div","side",b.h?el("p","kick",b.eyebrow):null,el("h2",null,b.h||b.eyebrow)),main));
  });
}
blocks("booksummary",DATA.book); blocks("story-blocks",DATA.pages.story); blocks("doctrine",DATA.pages.concepts); blocks("discipline",DATA.pages.discipline);
(function(){
  const c=DATA.constraints, box=(k,h,a)=>el("div","box "+k,el("h4",null,h),el("ul",null,a.map(x=>el("li",null,x))));
  $("con-title").textContent=c.title.replace(/^Mandate — w/,"W"); $("con").append(box("ok","Permitted",c.permitted),box("no","Restricted by broker",c.restricted)); $("connote").textContent=c.note;
})();

/* ---- the lab: six covers on a rack ---- */
const O="#F0386B",K="#0A0A0E",B="#F6F0E8",T="#12A79D",R="#C8102E",M="#7A6BC8";
const PAPERS=[
  ["riskmgmt","Investment Risk","Nov 2022",M,[[O,"M0 150L60 40L92 96L128 20L200 150Z"],[K,"M0 150L70 84L104 128L140 70L200 130V150Z"],[B,"M126 0L136 0L108 118L100 112Z"]]],
  ["riskfinal","Risk Management Final","Dec 2022",O,[[R,"M100 6L150 150H50Z"],[M,"M100 6L112 150H50Z"],[K,"M0 150L14 118L28 150L42 122L56 150L144 150L158 120L172 150L186 116L200 150Z"]]],
  ["starbucks","The Coffee Float","Dec 2022","#F5C242",[[T,"M0 100L200 60V150H0Z"],[B,"M62 52H142L132 134H72Z"],[K,"M62 52H142L140 66H64Z"],[O,"M67 84H138L135 108H69Z"]]],
  ["analytics","Data Analytics","Apr 2023",K,[[M,"M0 0H200L0 110Z"],[O,"M12 78L100 26L188 78L100 128Z"],[B,"M34 78L100 42L166 78L100 112Z"],[T,"M76 78L100 52L124 78L100 104Z"],[K,"M90 78L100 66L110 78L100 90Z"]]],
  ["insops","Insurance Operations","May 2023",R,[[M,"M0 0L200 150H0Z"],[B,"M22 82Q100 -26 178 82Z"],[K,"M74 82Q100 -26 126 82Z"],[B,"M97 82H103V136H97Z"]]],
  ["market","Market Overview","Aug 2023",B,[[O,"M0 0H200V74L0 112Z"],[R,"M0 112L200 74V96L0 134Z"],[K,"M0 150V104H24V74H52V96H70V34H98V90H118V58H146V84H164V48H186V100H200V150Z"]]]];
(function(){
  const NS="http://www.w3.org/2000/svg", mk=(t,a)=>{ const e=document.createElementNS(NS,t); for(const k in a) e.setAttribute(k,a[k]); return e; };
  PAPERS.forEach(([id,name,when,bg,shapes])=>{
    const s=mk("svg",{viewBox:"0 0 200 150","aria-hidden":"true"}); s.append(mk("rect",{width:200,height:150,fill:bg}));
    shapes.forEach(([f,d])=>s.append(mk("path",{fill:f,d:d})));
    const b=on(button("cover",s,el("span",null,el("small",null,when),name)),()=>go("ideation",id)); b.dataset.id=id; $("rack").append(b);
  });
})();
function paper(id,jump){
  const k=PAPERS.some(p=>p[0]===id)?id:PAPERS[0][0];
  PAPERS.forEach(p=>{$("con-"+p[0]).hidden=p[0]!==k;}); [...$("rack").children].forEach(b=>b.setAttribute("aria-pressed",b.dataset.id===k));
  if(jump) land($("con-"+k));
}
function land(e){ e.scrollIntoView(); const h=e.querySelector("h2"); if(h){ h.tabIndex=-1; h.focus({preventScroll:true}); } }

/* ---- the dispatch: disclosure first, then one article at a time ---- */
const ARTS=(DISPATCH&&DISPATCH.articles)||[];
(function(){
  const root=$("panel-dispatch"); if(!DISPATCH) return; const dd=DISPATCH.disclosure;
  root.append(el("section","disclose",el("h2",null,dd.h),el("div","twocol",dd.p.map(x=>el("p","prose",x)))));
  root.append(el("section",null,el("h2",null,DISPATCH.title),el("div","stories",ARTS.map(a=>{ const b=on(button(null,a.h,el("small",null,a.kicker)),()=>go("dispatch",a.id)); b.dataset.id=a.id; return b; }))));
  ARTS.forEach(a=>{
    const e=el("article","read",el("div","side",el("p","kick",a.kicker),el("h2",null,a.h),el("p","dek",a.dek),
      el("p","by","Written by Claude, an AI model, at the operator’s prompt. Derived from the operator’s own record.")),
      el("div","main",el("div","art-body",a.p.map(x=>el("p","prose",x))),el("h3","gap","Drawn from"),el("ul","points",a.sources.map(x=>el("li",null,x)))));
    e.id="dx-"+a.id; root.append(e);
  });
})();
function article(id,jump){
  if(!ARTS.length) return; const k=ARTS.some(a=>a.id===id)?id:ARTS[0].id;
  ARTS.forEach(a=>{$("dx-"+a.id).hidden=a.id!==k;});
  document.querySelectorAll(".stories button").forEach(b=>b.setAttribute("aria-pressed",b.dataset.id===k));
  if(jump) land($("dx-"+k));
}

/* ---- the curve ---- */
const cv=$("curve"), ctx=cv.getContext("2d"), tip=$("ctip");
const CPS=DATA.curve.cps, DAYS=DATA.curve.dates, SPY=DAYS.map(d=>(DATA.curve.bench||{})[d]??null);
const css=n=>getComputedStyle(document.documentElement).getPropertyValue(n).trim();
const P={l:4,r:54,t:14,b:28};
let V={}, hover=-1, run=0;
const nice=d=>MONTHS[+d.slice(4,6)-1]+" "+(+d.slice(6,8));
const X=i=>P.l+(V.n<2?.5:i/(V.n-1))*(cv.clientWidth-P.l-P.r);
const Y=v=>P.t+(1-(v-V.lo)/(V.hi-V.lo))*(cv.clientHeight-P.t-P.b);
function paint(p){
  const W=cv.clientWidth,H=cv.clientHeight,dpr=devicePixelRatio||1; if(!W) return;
  cv.width=W*dpr; cv.height=H*dpr; ctx.setTransform(dpr,0,0,dpr,0,0);
  const acc=css("--accent"), n=Math.max(1,Math.floor(V.n*p)), zero=Y(Math.max(V.lo,Math.min(V.hi,0)));
  ctx.font="600 14px "+css("--label"); ctx.textBaseline="middle"; ctx.lineWidth=1;
  for(let g=V.lo;g<=V.hi+.001;g+=V.step){
    ctx.strokeStyle=Math.abs(g)<.001?css("--faint"):css("--grid"); ctx.beginPath(); ctx.moveTo(P.l,Y(g)); ctx.lineTo(W-P.r,Y(g)); ctx.stroke();
    ctx.fillStyle=css("--muted"); ctx.textAlign="left"; ctx.fillText((g>0?"+":g<0?MINUS:"")+Math.abs(+g.toFixed(1))+"%",W-P.r+8,Y(g));
  }
  let edge=-1e9;
  V.ticks.forEach(t=>{ const w=ctx.measureText(t.label).width, x=Math.min(X(t.i),W-P.r-w); if(x>=edge+14){ ctx.fillText(t.label,x,H-9); edge=x+w; } });
  ctx.beginPath(); ctx.moveTo(X(0),zero); for(let i=0;i<n;i++) ctx.lineTo(X(i),Y(V.v[i])); ctx.lineTo(X(n-1),zero); ctx.closePath();
  /* two flat colours that meet at zero: made money above, lost it below */
  [["--fill-up",0,zero],["--fill-down",zero,H-zero]].forEach(([c,y,h])=>{ ctx.save(); const area=new Path2D(); area.rect(0,y,W,h); ctx.clip(area); ctx.fillStyle=css(c); ctx.fill(); ctx.restore(); });
  if(V.spy){ ctx.setLineDash([6,5]); ctx.strokeStyle=css("--compare"); ctx.lineWidth=1.75; ctx.beginPath(); let s=false; V.spy.slice(0,n).forEach((v,i)=>{ if(v==null) return; s?ctx.lineTo(X(i),Y(v)):ctx.moveTo(X(i),Y(v)); s=true; }); ctx.stroke(); ctx.setLineDash([]); }
  ctx.beginPath(); for(let i=0;i<n;i++) i?ctx.lineTo(X(i),Y(V.v[i])):ctx.moveTo(X(i),Y(V.v[i])); ctx.strokeStyle=acc; ctx.lineWidth=3; ctx.lineJoin="miter"; ctx.stroke();
  const at=hover>=0?hover:p>=1?V.n-1:-1;
  if(at>=0){ if(hover>=0){ ctx.strokeStyle=css("--faint"); ctx.lineWidth=1; ctx.beginPath(); ctx.moveTo(X(at),P.t); ctx.lineTo(X(at),H-P.b); ctx.stroke(); }
    ctx.beginPath(); ctx.arc(X(at),Y(V.v[at]),5.5,0,7); ctx.fillStyle=css("--bone"); ctx.fill(); }
}
function trace(){
  const me=++run; if(still||document.hidden){ paint(1); return; }
  let t0=null; const step=t=>{ if(me!==run) return; t0=t0??t; const p=Math.min(1,(t-t0)/800); paint(p); if(p<1) requestAnimationFrame(step); };
  requestAnimationFrame(step); setTimeout(()=>{ if(me===run) paint(1); },1100);
}
function view(o){
  hover=-1; tip.style.display="none";
  const s=o.from, d=DAYS.slice(s), v=CPS.slice(s).map(c=>((1+c)/(1+CPS[s])-1)*100);
  /* the benchmark has weekly closes only: rebase it on the one nearest the window's own base */
  let spy=null, last=null; const k=SPY.map((x,i)=>x==null?-1:i).filter(i=>i>=0), base=k.reduce((a,b)=>Math.abs(b-s)<Math.abs(a-s)?b:a,k[0]??-1);
  if(!o.day&&base>=0){ spy=SPY.slice(s).map(x=>x==null?null:(x/SPY[base]-1)*100); spy.forEach(x=>{ if(x!=null) last=x; }); if(spy.filter(x=>x!=null).length<3) spy=null; }
  const all=v.concat(spy?spy.filter(x=>x!=null):[]), lo=Math.min(0,...all), hi=Math.max(0,...all);
  const step=[.5,1,2,5,10,20,50].find(x=>(hi-lo)/x<=5.5)||100, ticks=[]; let seen="";
  d.forEach((x,i)=>{ const m=x.slice(0,6); if(o.day||m!==seen){ ticks.push({i,label:o.day?nice(x):MONTHS[+m.slice(4)-1]+(m.slice(4)==="01"||!i?" ’"+m.slice(2,4):"")}); seen=m; } });
  V={v,d,spy,n:v.length,step,ticks,lo:Math.floor(lo/step)*step,hi:Math.ceil(hi/step)*step}; if(V.lo===V.hi) V.hi+=step;
  const mark=(c,t,x)=>el("span",null,c?el("i",c===1?"":c):null,t,el("b",null,pct(x)));
  $("marks").replaceChildren(mark(1,o.name,v[v.length-1]),spy?mark("spy","S&P 500",last):"",mark(0,"High",Math.max(...v)),mark(0,"Low",Math.min(...v)));
  cv.setAttribute("aria-label","Time-weighted return, "+o.name.toLowerCase()+": "+pct(v[v.length-1])+(spy?" against "+pct(last)+" for the S&P 500":"")+", from "+nice(d[0])+" to "+nice(d[d.length-1])+".");
  trace();
}
(function(){
  const end=DAYS[DAYS.length-1], dt=new Date(Date.UTC(+end.slice(0,4),+end.slice(4,6)-1,+end.slice(6)));
  const key=d=>d.toISOString().slice(0,10).replace(/-/g,"");
  /* every window opens on the last close at or before its start, which is how the tiles are figured */
  const before=k=>{ let i=0; DAYS.forEach((d,j)=>{ if(d<=k) i=j; }); return i; };
  const months=n=>{ const d=new Date(dt), day=d.getUTCDate(); d.setUTCDate(1); d.setUTCMonth(d.getUTCMonth()-n); d.setUTCDate(Math.min(day,new Date(Date.UTC(d.getUTCFullYear(),d.getUTCMonth()+1,0)).getUTCDate())); return before(key(d)); };
  const monday=new Date(dt); monday.setUTCDate(dt.getUTCDate()-((dt.getUTCDay()+6)%7)-1);
  const views=[["All","Since inception",0],["1Y","Trailing year",months(12)],["YTD","Year to date",before(end.slice(0,4)-1+"1231")],["6M","Six months",months(6)],["3M","Three months",months(3)],["1M","One month",months(1),1],["1W","This week",before(key(monday)),1]];
  toggles("tlviews",views.map(x=>x[0]),i=>view({name:views[i][1],from:views[i][2],day:!!views[i][3]}));
  const move=e=>{
    const w=cv.clientWidth-P.l-P.r, i=Math.max(0,Math.min(V.n-1,Math.round((e.offsetX-P.l)/w*(V.n-1)))); run++; hover=i; paint(1);
    tip.replaceChildren(el("span",null,nice(V.d[i])+", "+V.d[i].slice(0,4)),el("b",tone(V.v[i]),pct(V.v[i]))); tip.style.display="block";
    tip.style.transform="translate("+Math.max(0,Math.min(cv.clientWidth-tip.offsetWidth,X(i)-tip.offsetWidth/2))+"px,"+Math.max(0,Y(V.v[i])-tip.offsetHeight-14)+"px)";
  };
  cv.addEventListener("pointermove",move); cv.addEventListener("pointerdown",move);
  cv.addEventListener("pointerleave",()=>{ hover=-1; tip.style.display="none"; paint(1); });
  let t; addEventListener("resize",()=>{ clearTimeout(t); t=setTimeout(()=>paint(1),120); });
})();

/* ---- navigation: tabs, addresses, back button, digits ---- */
const TABS=[...document.querySelectorAll(".tab")], IDS=TABS.map(t=>t.dataset.panel);
const blade=$("blade");
let current="book";
function show(id,sub,first){
  const changed=id!==current; current=id; document.body.dataset.tab=id;
  TABS.forEach(t=>{ const me=t.dataset.panel===id; t.setAttribute("aria-selected",me); t.tabIndex=me?0:-1; $("panel-"+t.dataset.panel).hidden=!me; if(me&&t.scrollIntoView&&!first) t.parentNode.scrollLeft=t.offsetLeft-60; });
  if(changed){
    scrollTo({top:Math.min(scrollY,document.querySelector(".mast").offsetHeight+$("tape").offsetHeight),behavior:"instant"});
    if(!still&&!first){ const p=$("panel-"+id); [p,blade].forEach((e,i)=>{ const c=i?"go":"enter"; e.classList.remove(c); void e.offsetWidth; e.classList.add(c); }); setTimeout(()=>{ p.classList.remove("enter"); blade.classList.remove("go"); },680); }
  }
  if(id==="book") trace();
  if(id==="record") showWeek(sub?Math.max(0,WEEKS.findIndex(r=>r.slug===sub)):LATEST);
  if(id==="ideation") paper(sub,!!sub); if(id==="dispatch") article(sub,!!sub);
}
function parse(){
  const h=decodeURIComponent(location.hash.slice(1).replace(/%(?![0-9a-f]{2})/gi,"")), [a,b]=h.split("/");
  if(a.indexOf("dx-")===0) return ["dispatch",a.slice(3)];
  return a==="lab"?["ideation",b]:IDS.includes(a)?[a,b]:["book"];
}
function go(id,sub){ const h="#"+(id==="ideation"?"lab":id)+(sub?"/"+sub:""); if(location.hash!==h) history.pushState(null,"",h); show(id,sub); }
TABS.forEach(t=>on(t,()=>go(t.dataset.panel)));
document.querySelector(".tabs").addEventListener("keydown",e=>{
  const i=TABS.indexOf(document.activeElement), to={ArrowRight:i+1,ArrowLeft:i-1,Home:0,End:TABS.length-1}[e.key]; if(i<0||to==null) return;
  e.preventDefault(); const t=TABS[(to+TABS.length)%TABS.length]; t.focus(); go(t.dataset.panel);
});
document.addEventListener("keydown",e=>{ if(e.metaKey||e.ctrlKey||e.altKey||/^(input|textarea|select)$/i.test(e.target.tagName||"")) return; const t=TABS[+e.key-1]; if(t) go(t.dataset.panel); });
["popstate","hashchange"].forEach(n=>addEventListener(n,()=>{ const p=parse(); show(p[0],p[1]); }));
(function(){ const p=parse(); show(p[0],p[1],true); })();

/* ---- a newer edition? Pages caches the page for ten minutes ---- */
(function(){
  const BUILD="__BUILD_ID__"; if(!/^https?:$/.test(location.protocol)) return;
  fetch("version.json?t="+Date.now(),{cache:"no-store",credentials:"omit"}).then(r=>r.ok?r.json():null).then(j=>{
    if(!j||!/^[0-9a-f]{12}$/.test(j.build)||j.build===BUILD) return;
    const again=()=>location.replace(location.pathname+"?v="+j.build+location.hash);
    try{ const k="pb-stale-"+j.build; if(!sessionStorage.getItem(k)){ sessionStorage.setItem(k,"1"); again(); return; } }catch(e){}
    document.body.append(el("div","stalebar","A newer edition is published.",on(button(null,"Reload"),()=>location.replace(location.pathname+"?v="+Date.now()+location.hash))));
  }).catch(()=>{});
})();
})();
