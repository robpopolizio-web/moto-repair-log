(function(){
"use strict";
var NS="http://www.w3.org/2000/svg";
var BLUE="#1d45a8",GREY="#8b9099",INK="#121418";
function el(tag,attrs,parent,text){var e=document.createElementNS(NS,tag);for(var k in attrs)e.setAttribute(k,attrs[k]);if(text!=null)e.textContent=text;if(parent)parent.appendChild(e);return e}
function $(id){return document.getElementById(id)}

/* source pop-ups sit next to their (i) button */
document.querySelectorAll(".pop[popover]").forEach(function(p){
  p.addEventListener("toggle",function(e){
    if(e.newState!=="open")return;
    var btn=document.querySelector('[popovertarget="'+p.id+'"]');if(!btn)return;
    var b=btn.getBoundingClientRect();
    var left=Math.max(12,Math.min(b.right-p.offsetWidth,innerWidth-p.offsetWidth-12));
    p.style.left=left+"px";p.style.top=(b.bottom+8)+"px";
  });
});
addEventListener("scroll",function(){document.querySelectorAll(".pop:popover-open").forEach(function(p){p.hidePopover()})},{passive:true});

/* table of contents follows the reader */
var tocLinks=[].slice.call(document.querySelectorAll(".toc-rail a"));
if(tocLinks.length&&"IntersectionObserver" in window){
  var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){tocLinks.forEach(function(a){a.classList.toggle("on",a.getAttribute("href")==="#"+e.target.id)})}})},{rootMargin:"-30% 0px -60% 0px"});
  tocLinks.forEach(function(a){var t=document.querySelector(a.getAttribute("href"));if(t)io.observe(t)});
}

/* checklist counter */
var proc=document.querySelectorAll(".procedure input");
var cnt=document.querySelector("[data-count]")||$("proc-count");
if(proc.length&&cnt){
  var upd=function(){var k=0;proc.forEach(function(i){if(i.checked)k++});cnt.textContent=k+" of "+proc.length+" checked"};
  proc.forEach(function(i){i.addEventListener("change",upd)});upd();
}

/* owner-edited MT-07 page draws its two figures here */
function svgFor(box,h,label){var w=Math.max(300,box.clientWidth||600);var s=el("svg",{viewBox:"0 0 "+w+" "+h,role:"img","aria-label":label});box.appendChild(s);return {s:s,w:w}}
function partsChart(box,rows,max){
  rows=rows.slice().sort(function(a,b){return b[1]-a[1]});
  var RH=58,H=rows.length*RH+26,g=svgFor(box,H,"Failures per 100 roadworthiness tests by part, model against comparison group"),s=g.s,W=g.w,L=36,R=44;
  var x=function(v){return L+(W-L-R)*v/max};
  for(var t=0;t<=max;t+=2){el("line",{x1:x(t),x2:x(t),y1:0,y2:H-22,stroke:"#d3d6d0","stroke-width":1},s);el("text",{x:x(t),y:H-5,"text-anchor":"middle",class:"ax"},s,t+"%")}
  rows.forEach(function(r,i){
    var y=i*RH+17,cy=y+22,a=x(r[1]),b=x(r[2]),mr=r[1]>=r[2];
    el("text",{x:L,y:y,class:"lbl"},s,r[0]);
    el("line",{x1:Math.min(a,b),x2:Math.max(a,b),y1:cy,y2:cy,stroke:INK,"stroke-width":1.5},s);
    el("circle",{cx:b,cy:cy,r:6.5,fill:GREY},s);
    el("circle",{cx:a,cy:cy,r:7,fill:BLUE},s);
    el("text",{x:a+(mr?12:-12),y:cy+5,"text-anchor":mr?"start":"end",class:"val-m"},s,r[1].toFixed(1));
    el("text",{x:b+(mr?-12:12),y:cy+5,"text-anchor":mr?"end":"start",class:"val-g"},s,r[2].toFixed(1));
  });
}
function milesChart(box,m,g2){
  var box2=svgFor(box,300,"Failures per 100 roadworthiness tests by miles on the clock, model against comparison group"),s=box2.s,W=box2.w,H=300,L=40,R=18,T=20,B=60,max=30;
  var cats=W<480?["Under 5k","5k to 10k","10k to 20k","20k to 40k","Over 40k"]:["Under 5,000","5,000 to 10,000","10,000 to 20,000","20,000 to 40,000","Over 40,000"];
  var x=function(i){return L+(W-L-R)*(i+.5)/cats.length},y=function(v){return T+(H-T-B)*(1-v/max)};
  [0,10,20,30].forEach(function(t){el("line",{x1:L,x2:W-R,y1:y(t),y2:y(t),stroke:"#d3d6d0","stroke-width":1},s);el("text",{x:L-8,y:y(t)+4,"text-anchor":"end",class:"ax"},s,t+"%")});
  cats.forEach(function(c,i){var p=c.split(" to ");el("text",{x:x(i),y:H-B+20,"text-anchor":"middle",class:"ax"},s,p[0]+(p[1]?" to":""));if(p[1])el("text",{x:x(i),y:H-B+35,"text-anchor":"middle",class:"ax"},s,p[1])});
  el("text",{x:(L+W-R)/2,y:H-3,"text-anchor":"middle",class:"lbl"},s,"Miles on the clock at the test");
  function line(d,o,col,cls){
    el("polyline",{points:d.map(function(v,i){return x(i)+","+y(v)}).join(" "),fill:"none",stroke:col,"stroke-width":2.4,"stroke-linejoin":"round"},s);
    d.forEach(function(v,i){var up=v>=o[i];el("circle",{cx:x(i),cy:y(v),r:5.5,fill:col,stroke:"#eef0ec","stroke-width":2},s);el("text",{x:x(i),y:y(v)+(up?-12:22),"text-anchor":"middle",class:cls},s,v.toFixed(1))});
  }
  line(g2,m,GREY,"val-g");line(m,g2,BLUE,"val-m");
}
if($("fig-parts")){
  partsChart($("fig-parts"),[["Lights and electrics",8.8,5.9],["Reflectors",3.8,1.9],["Wheels and bearings",2.6,2.1],["Brakes",2.1,2.3],["Suspension and steering",1.2,1.1],["Engine and exhaust",1.1,0.4]],10);
}
if($("fig-miles")){milesChart($("fig-miles"),[7.6,11.3,15.8,21.3,24.0],[7.2,9.4,12.0,16.1,19.7])}

/* model index tables (brand and type pages): rows are in the HTML; this adds filter, chips, sort and "show all" */
document.querySelectorAll("[data-index]").forEach(function(wrap){
  var table=wrap.querySelector("table"),tb=table.querySelector("tbody"),rows=[].slice.call(tb.rows);
  var q=wrap.querySelector("input[type=search]"),chips=wrap.querySelector(".chips"),more=wrap.querySelector(".more-btn"),count=wrap.querySelector(".index-count");
  var LIMIT=+wrap.dataset.limit||25,all=false,type="",sortK=null,dir=1;
  if(chips){chips.querySelectorAll("button").forEach(function(b){b.addEventListener("click",function(){type=b.dataset.type;chips.querySelectorAll("button").forEach(function(x){x.setAttribute("aria-pressed",x===b?"true":"false")});draw()})})}
  function key(r,k){var v=r.dataset[k];if(k==="m")return v;return v===""||v==null?null:+v}
  function draw(){
    var text=q?q.value.toLowerCase().replace(/[^a-z0-9]/g,""):"";
    var vis=rows.filter(function(r){return(!type||(" "+r.dataset.types+" ").indexOf(" "+type+" ")>=0)&&(!text||r.dataset.s.indexOf(text)>=0)});
    if(sortK){vis.sort(function(a,b){var va=key(a,sortK),vb=key(b,sortK);if(sortK==="m")return dir*String(va).localeCompare(String(vb));if(va==null&&vb==null)return 0;if(va==null)return 1;if(vb==null)return -1;return dir*(va-vb)})}
    var show=all||text?vis:vis.slice(0,LIMIT);
    rows.forEach(function(r){r.hidden=true});
    show.forEach(function(r){r.hidden=false;tb.appendChild(r)});
    if(count)count.textContent="Showing "+show.length+" of "+vis.length+" models";
    if(more){more.hidden=show.length>=vis.length;more.textContent="Show all "+vis.length+" models"}
  }
  table.querySelectorAll("thead th[data-sort]").forEach(function(th){
    var b=document.createElement("button");b.type="button";b.textContent=th.textContent;th.textContent="";th.appendChild(b);
    b.addEventListener("click",function(){var k=th.dataset.sort;if(sortK===k)dir=-dir;else{sortK=k;dir=(k==="m"||k==="d")?1:-1}
      table.querySelectorAll("thead th[data-sort]").forEach(function(o){o.setAttribute("aria-sort",o===th?(dir===1?"ascending":"descending"):"none")});draw()});
  });
  if(q)q.addEventListener("input",draw);
  if(more)more.addEventListener("click",function(){all=true;draw()});
  wrap.classList.add("js");
  draw();
});
})();
