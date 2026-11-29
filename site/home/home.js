(function(){
"use strict";
var NS="http://www.w3.org/2000/svg";
var fmt=new Intl.NumberFormat("en-GB");
var reduce=window.matchMedia("(prefers-reduced-motion: reduce)").matches;

/* ---------- Fig. 1: linked callouts and key ---------- */
var bike=document.querySelector(".bike");
var keyRows=[].slice.call(document.querySelectorAll(".key li"));
function light(p){
  bike.classList.toggle("has-active",!!p);
  bike.querySelectorAll(".part,.co").forEach(function(g){g.classList.toggle("on",g.dataset.p===p);if(g.classList.contains("co"))g.setAttribute("aria-pressed",g.dataset.p===p?"true":"false")});
  keyRows.forEach(function(li){li.classList.toggle("on",li.dataset.p===p)});
}
bike.querySelectorAll(".co").forEach(function(c){
  c.addEventListener("mouseenter",function(){light(c.dataset.p)});
  c.addEventListener("mouseleave",function(){light(null)});
  c.addEventListener("focus",function(){light(c.dataset.p)});
  c.addEventListener("blur",function(){light(null)});
  c.addEventListener("click",function(){light(c.dataset.p)});
});
bike.querySelectorAll(".part").forEach(function(g){
  g.addEventListener("mouseenter",function(){light(g.dataset.p)});
  g.addEventListener("mouseleave",function(){light(null)});
});
keyRows.forEach(function(li){
  li.tabIndex=0;li.setAttribute("role","button");li.setAttribute("aria-label",li.querySelector(".k").textContent+": "+li.querySelector(".v").textContent+" failures per 100 tests. Show on drawing");
  li.addEventListener("mouseenter",function(){light(li.dataset.p)});
  li.addEventListener("mouseleave",function(){light(null)});
  li.addEventListener("focus",function(){light(li.dataset.p)});
  li.addEventListener("blur",function(){light(null)});
  li.addEventListener("click",function(){light(li.dataset.p)});
});

/* entrance: a pen plots over a faint ghost of the drawing, once */
if(!reduce && bike.animate){
  var ghost=document.createElementNS(NS,"g");ghost.setAttribute("class","ghost");ghost.setAttribute("aria-hidden","true");
  bike.querySelectorAll(".base,.part").forEach(function(g){ghost.appendChild(g.cloneNode(true))});
  ghost.querySelectorAll("[data-p]").forEach(function(n){n.removeAttribute("data-p");n.setAttribute("class","")});
  bike.insertBefore(ghost,bike.querySelector(".base"));
  setTimeout(function(){ghost.remove()},1400);
  var strokes=bike.querySelectorAll(".base path,.base circle,.base rect,.part path,.part circle,.part rect");
  strokes.forEach(function(el,i){
    if(el.getAttribute("stroke-dasharray")){el.animate([{opacity:.25},{opacity:1}],{duration:500,delay:300,fill:"backwards"});return;}
    var len=el.getTotalLength?el.getTotalLength():600;
    el.style.strokeDasharray=len+" "+len;
    var a=el.animate([{strokeDashoffset:len,opacity:.3},{strokeDashoffset:0,opacity:1}],{duration:500+Math.min(len,500),delay:Math.min(i*6,400),easing:"cubic-bezier(.16,1,.3,1)",fill:"backwards"});
    a.onfinish=function(){el.style.strokeDasharray=""};
  });
  bike.querySelector(".callouts").animate([{opacity:.4,transform:"translateY(4px)"},{opacity:1,transform:"none"}],{duration:400,delay:200,easing:"cubic-bezier(.16,1,.3,1)",fill:"backwards"});
}

/* ---------- Bike lookup (answers in place; model pages are not built yet) ---------- */
var B=window.BIKES||[];
var q=document.getElementById("q"),wrap=document.getElementById("results-wrap"),list=document.getElementById("results"),note=document.getElementById("results-note");
var norm=function(s){return String(s).toLowerCase().replace(/[^a-z0-9]+/g,"")};
/* names riders type that differ from the catalogue name */
var ALIAS={fz07:["mt07"],fz09:["mt09"],fz10:["mt10"],fz03:["mt03"],r1:["yzfr1"],r6:["yzfr6"],r3:["yzfr3"],r125:["yzfr125"],gixxer:["gsxr"],busa:["hayabusa"],fireblade:["cbr900rr","cbr929rr","cbr954rr","cbr1000rr"],blade:["cbr900rr","cbr929rr","cbr954rr","cbr1000rr"],strom:["vstrom"],wee:["vstrom650"],tracer:["tracer","mt09tracer"],harley:["harleydavidson"],hd:["harleydavidson"],beemer:["bmw"]};
var rows=B.map(function(b){
  var words=(b[1]).toLowerCase().split(/[^a-z0-9]+/).filter(Boolean).map(norm);
  return {b:b,all:norm(b[0]+" "+b[1]+" "+b[3]),make:norm(b[0]),model:norm(b[1]),words:words};
});
var dupe={};rows.forEach(function(r){var k=r.make+"|"+r.model;dupe[k]=(dupe[k]||0)+1});
function tokScore(r,t){
  if(r.model===t)return 10;
  if(r.model.indexOf(t)===0)return 6;
  for(var i=0;i<r.words.length;i++)if(r.words[i].indexOf(t)===0)return 5;
  if(r.make.indexOf(t)===0)return 3;
  if(r.all.indexOf(t)>=0)return 1;
  return 0;
}
function search(text){
  var toks=text.toLowerCase().split(/\s+/).map(norm).filter(Boolean);
  if(!toks.length)return {hits:[],total:0};
  var hits=[];
  rows.forEach(function(r){
    var sc=0;
    for(var i=0;i<toks.length;i++){
      var alts=[toks[i]].concat(ALIAS[toks[i]]||[]),best=0;
      alts.forEach(function(t){best=Math.max(best,tokScore(r,t))});
      if(!best)return;
      sc+=best;
    }
    hits.push({r:r,s:sc});
  });
  hits.sort(function(x,y){return y.s-x.s||y.r.b[4]-x.r.b[4]});
  return {hits:hits.slice(0,8).map(function(h){return h.r}),total:hits.length};
}
var sel=-1,shown=[];
function years(b){return b[6]?(b[7]&&b[7]!==b[6]?b[6]+" to "+b[7]:String(b[6])):""}
function render(){
  var text=q.value.trim(),res=search(text);
  shown=res.hits;sel=-1;list.innerHTML="";note.textContent="";
  q.removeAttribute("aria-activedescendant");
  if(!text){wrap.hidden=true;q.setAttribute("aria-expanded","false");return}
  if(!shown.length){
    var e=document.createElement("li");e.className="empty";
    e.textContent="No bike matches “"+text+"”. Try the make and model, like “Honda CB500”, or an engine size, like “650”.";
    list.appendChild(e);
  }
  var anyRecall=false;
  shown.forEach(function(r,i){
    var b=r.b,li=document.createElement("li");li.setAttribute("role","option");li.id="r"+i;li.className="hit";
    var nm=document.createElement("span");nm.className="nm";nm.textContent=b[0]+" "+b[1];
    var extra=[];if(b[3])extra.push(b[3]+" cc");if(dupe[r.make+"|"+r.model]>1&&years(b))extra.push(years(b));
    if(extra.length){var sm=document.createElement("small");sm.textContent=extra.join(", ");nm.appendChild(sm)}
    li.appendChild(nm);
    if(b[5]){anyRecall=true;var rc=document.createElement("span");rc.className="rc";rc.textContent=b[5]+(b[5]===1?" recall notice":" recall notices");li.appendChild(rc)}
    else li.appendChild(document.createElement("span"));
    var mt=document.createElement("span");mt.className="mt";
    var parts=[b[4]>=100?fmt.format(b[4])+" UK inspections":(b[4]?"Too few UK inspections to show rates":"No UK inspections yet")];
    if(b[8])parts.push(fmt.format(b[8])+(b[8]===1?" US owner complaint":" US owner complaints"));
    mt.textContent=parts.join(" · ");
    li.appendChild(mt);list.appendChild(li);
  });
  var lines=[];
  if(res.total>shown.length)lines.push("And "+fmt.format(res.total-shown.length)+" more. Keep typing to narrow it down.");
  if(anyRecall)lines.push("Recall notices count every notice filed for the model in the US, Canada, the UK, the EU and Japan, across all years, so one defect can be counted more than once.");
  note.textContent=lines.join(" ");note.hidden=!lines.length;
  wrap.hidden=false;q.setAttribute("aria-expanded","true");
}
function move(d){
  if(!shown.length)return;
  sel=(sel+d+shown.length)%shown.length;
  [].forEach.call(list.children,function(li,i){li.setAttribute("aria-selected",i===sel?"true":"false")});
  q.setAttribute("aria-activedescendant","r"+sel);
  list.children[sel].scrollIntoView({block:"nearest"});
}
q.addEventListener("input",render);
q.addEventListener("keydown",function(e){
  if(e.key==="ArrowDown"){e.preventDefault();move(1)}
  else if(e.key==="ArrowUp"){e.preventDefault();move(-1)}
  else if(e.key==="Escape"){q.value="";render()}
});
document.addEventListener("click",function(e){if(!e.target.closest(".lookup")){wrap.hidden=true;q.setAttribute("aria-expanded","false")}});
q.addEventListener("focus",function(){if(q.value.trim())render()});
document.querySelectorAll(".try button").forEach(function(b){b.addEventListener("click",function(){q.value=b.dataset.q;render();q.focus()})});
function toLookup(){document.getElementById("find").scrollIntoView({behavior:reduce?"auto":"smooth"});setTimeout(function(){q.focus({preventScroll:true})},reduce?0:450)}
document.getElementById("back-to-lookup").addEventListener("click",toLookup);
var mob=document.getElementById("mob-lookup");
mob.addEventListener("click",toLookup);
if("IntersectionObserver" in window){
  var vis=new Map();
  var mo=new IntersectionObserver(function(es){es.forEach(function(e){vis.set(e.target,e.isIntersecting)});var any=false;vis.forEach(function(v){if(v)any=true});mob.hidden=any},{threshold:0});
  mo.observe(document.querySelector(".lookup"));mo.observe(document.querySelector(".close"));
}

function el(tag,attrs,parent,text){var e=document.createElementNS(NS,tag);for(var k in attrs)e.setAttribute(k,attrs[k]);if(text!=null)e.textContent=text;if(parent)parent.appendChild(e);return e}

/* ---------- Contents by make (catalog, models with a page) ---------- */
var makes=[["Honda",564],["Yamaha",387],["Suzuki",275],["Kawasaki",402],["Triumph",198],["BMW",166],["Piaggio",123],["Harley-Davidson",377],["Ducati",160],["Aprilia",106],["KTM",128],["Peugeot",55],["Lambretta",56],["Gilera",30],["SYM",77],["Lexmoto",70],["Moto Guzzi",67],["Royal Enfield",41],["BSA",74],["Kymco",54],["Vespa",60],["Norton",49],["AJS",46],["Buell",34]];
var toc=document.getElementById("toc");
makes.slice().sort(function(x,y){return x[0].localeCompare(y[0])}).forEach(function(m){
  var li=document.createElement("li");
  li.innerHTML='<span class="mk"></span><span class="ld" aria-hidden="true"></span><span class="ct"></span>';
  li.querySelector(".mk").textContent=m[0];li.querySelector(".ct").textContent=m[1];
  li.setAttribute("aria-label",m[0]+", "+m[1]+" models");
  toc.appendChild(li);
});

var types=[["Adventure",87],["Bagger",28],["Café racer",13],["Classic",67],["Cruiser",282],["Dirt bike",67],["Dual sport",116],["Electric",20],["Flat tracker",6],["Minibike",7],["Modern classic",63],["Moped (50 cc)",131],["Muscle",24],["Naked",349],["Scooter",323],["Scrambler",7],["Sidecar",4],["Sport touring",101],["Superbike",68],["Supermoto",29],["Supersport",128],["Touring",87],["Trials",3],["Tricycle",20],["Underbone",14]];
var tt=document.getElementById("toc-types");
types.forEach(function(m){
  var li=document.createElement("li");
  li.innerHTML='<span class="mk"></span><span class="ld" aria-hidden="true"></span><span class="ct"></span>';
  li.querySelector(".mk").textContent=m[0];li.querySelector(".ct").textContent=m[1];
  li.setAttribute("aria-label",m[0]+", "+m[1]+" models");
  tt.appendChild(li);
});

/* ---------- Thumb index follows the reader ---------- */
var tabs={};document.querySelectorAll(".thumbs a").forEach(function(a){tabs[a.dataset.t]=a});
if("IntersectionObserver" in window){
  var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){for(var k in tabs)tabs[k].classList.toggle("on",k===e.target.dataset.tab)}})},{rootMargin:"-45% 0px -50% 0px"});
  document.querySelectorAll("[data-tab]").forEach(function(s){io.observe(s)});
}
})();
