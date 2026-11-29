(function(){
"use strict";
var NS="http://www.w3.org/2000/svg";
var fmt=new Intl.NumberFormat("en-GB");
var BLUE="#1d45a8",GREY="#8b9099",INK="#121418";
function el(tag,attrs,parent,text){var e=document.createElementNS(NS,tag);for(var k in attrs)e.setAttribute(k,attrs[k]);if(text!=null)e.textContent=text;if(parent)parent.appendChild(e);return e}
function $(id){return document.getElementById(id)}
function svgFor(box,h,label){var w=Math.max(300,box.clientWidth||600);var s=el("svg",{viewBox:"0 0 "+w+" "+h,role:"img","aria-label":label});box.appendChild(s);return {s:s,w:w}}

/* ---------- source pop-ups sit next to their (i) button ---------- */
document.querySelectorAll(".pop[popover]").forEach(function(p){
  p.addEventListener("toggle",function(e){
    if(e.newState!=="open")return;
    var b=document.querySelector('[popovertarget="'+p.id+'"]').getBoundingClientRect();
    var left=Math.max(12,Math.min(b.right-p.offsetWidth,innerWidth-p.offsetWidth-12));
    p.style.left=left+"px";p.style.top=(b.bottom+8)+"px";
  });
});
addEventListener("scroll",function(){document.querySelectorAll(".pop:popover-open").forEach(function(p){p.hidePopover()})},{passive:true});

/* ---------- table of contents follows the reader ---------- */
var tocLinks=[].slice.call(document.querySelectorAll(".toc-rail a"));
if(tocLinks.length&&"IntersectionObserver" in window){
  var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){tocLinks.forEach(function(a){a.classList.toggle("on",a.getAttribute("href")==="#"+e.target.id)})}})},{rootMargin:"-30% 0px -60% 0px"});
  tocLinks.forEach(function(a){var t=document.querySelector(a.getAttribute("href"));if(t)io.observe(t)});
}

/* ---------- model page: part comparison (dot and line) ---------- */
function partsChart(box,rows,max){
  rows=rows.slice().sort(function(a,b){return b[1]-a[1]});
  var RH=58,H=rows.length*RH+26,g=svgFor(box,H,"Failures per 100 UK MOT tests by part, model against comparison group"),s=g.s,W=g.w,L=36,R=44;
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
  var box2=svgFor(box,300,"Failures per 100 UK MOT tests by miles on the clock, model against comparison group"),s=box2.s,W=box2.w,H=300,L=40,R=18,T=20,B=60,max=30;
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
  /* Owner-approved MT-07 figures: MT-07 / other mid-size bikes */
  partsChart($("fig-parts"),[["Lights and electrics",8.8,7.9],["Reflectors",3.8,1.9],["Wheels and bearings",2.6,3.9],["Brakes",2.1,5.3],["Suspension and steering",1.2,2.5]],10);
  milesChart($("fig-miles"),[7.6,11.3,15.8,21.3,24.0],[9.5,11.7,15.6,20.5,22.7]);
}

/* ---------- checklist counter ---------- */
var proc=document.querySelectorAll(".procedure input");
if(proc.length){
  var upd=function(){var n=0;proc.forEach(function(i){if(i.checked)n++});$("proc-count").textContent=n+" of "+proc.length+" checked"};
  proc.forEach(function(i){i.addEventListener("change",upd)});upd();
}

/* ---------- brand page ---------- */
var D=window.BRAND;
if(D){
  var M=D.models;
  M.forEach(function(r){r.d=r.a!=null?Math.round((r.a-r.e)*10)/10:null});
  var sum=function(k){return M.reduce(function(a,r){return a+(r[k]||0)},0)};
  var campaigns=D.years.reduce(function(a,y){return a+y[1]},0);
  var put=function(k,v){document.querySelectorAll('[data-k="'+k+'"]').forEach(function(e){e.textContent=v})};
  put("models",fmt.format(M.length));put("tests",fmt.format(sum("t")));put("recalls",fmt.format(sum("r")));put("complaints",fmt.format(sum("k")));
  put("brandn",fmt.format(D.brand.n));put("brandA",D.brand.a.toFixed(1));put("brandE",D.brand.e.toFixed(1));put("campaigns",fmt.format(campaigns));

  /* Fig. 2: diverging dots, top 20 by tests */
  (function(){
    var top=M.filter(function(r){return r.d!=null}).slice(0,20).sort(function(a,b){return a.d-b.d});
    var less=top.filter(function(r){return r.d<-0.5}).length,more=top.filter(function(r){return r.d>0.5}).length;
    var same=top.length-less-more;
    $("fig-models-title").textContent="Of Yamaha's 20 most-tested models, "+less+" fail less than bikes their size, "+more+" fail more and "+same+" about the same";
    var RH=30,H=top.length*RH+34,g=svgFor($("fig-models"),H,"Yamaha models against bikes their size at the same mileage"),s=g.s,W=g.w;
    var lab=Math.min(170,W*0.36),L=lab+10,R=46,ext=Math.max(6,Math.ceil((Math.max.apply(null,top.map(function(r){return Math.abs(r.d)}))+3)/4)*4);
    var x=function(v){return L+(W-L-R)*(v+ext)/(2*ext)};
    for(var t=-ext;t<=ext;t+=ext/2){el("line",{x1:x(t),x2:x(t),y1:0,y2:H-24,stroke:t===0?GREY:"#dfe2dc","stroke-width":t===0?2:1},s);el("text",{x:x(t),y:H-6,"text-anchor":"middle",class:"ax"},s,(t>0?"+":"")+t)}
    top.forEach(function(r,i){
      var cy=i*RH+16,col=Math.abs(r.d)<=0.5?GREY:(r.d<0?BLUE:INK);
      el("text",{x:lab,y:cy+4,"text-anchor":"end",class:"lbl"},s,r.m);
      el("line",{x1:x(0),x2:x(r.d),y1:cy,y2:cy,stroke:col,"stroke-width":2},s);
      el("circle",{cx:x(r.d),cy:cy,r:6,fill:col},s);
      var flip=r.d<0&&x(r.d)-L<44;
      el("text",{x:r.d<0&&!flip?x(r.d)-11:x(r.d)+11,y:cy+4,"text-anchor":r.d<0&&!flip?"end":"start",class:Math.abs(r.d)<=0.5?"val-g":(r.d<0?"val-m":"val-k")},s,(r.d>0?"+":r.d<0?"−":"")+Math.abs(r.d).toFixed(1));
    });
  })();

  /* Fig. 3: recall campaigns per year */
  (function(){
    var byY={};D.years.forEach(function(y){byY[y[0]]=y[1]});
    var ys=[];for(var y=2000;y<=2026;y++)ys.push([y,byY[y]||0]);
    var g=svgFor($("fig-years"),220,"Yamaha US recall campaigns per year, 2000 to 2026"),s=g.s,W=g.w,H=220,L=28,R=6,T=18,B=30;
    var mx=Math.max.apply(null,ys.map(function(v){return v[1]})),bw=(W-L-R)/ys.length;
    var yv=function(v){return T+(H-T-B)*(1-v/mx)};
    for(var t=0;t<=mx;t+=2){el("line",{x1:L,x2:W-R,y1:yv(t),y2:yv(t),stroke:"#dfe2dc"},s);el("text",{x:L-6,y:yv(t)+4,"text-anchor":"end",class:"ax"},s,t)}
    ys.forEach(function(v,i){
      var x0=L+i*bw+bw*.18,w=bw*.64;
      if(v[1])el("rect",{x:x0,y:yv(v[1]),width:w,height:yv(0)-yv(v[1]),fill:BLUE},s);
      if(v[1]&&bw>16)el("text",{x:x0+w/2,y:yv(v[1])-5,"text-anchor":"middle",class:"val-m sm"},s,v[1]);
      if(v[0]%5===0)el("text",{x:x0+w/2,y:H-10,"text-anchor":"middle",class:"ax"},s,v[0]);
    });
  })();

  /* Model index: filter, type chips, sort, show more */
  (function(){
    var tb=document.querySelector("#mtable tbody"),q=$("mfilter"),chips=$("chips"),more=$("mmore"),count=$("mcount");
    var sortK="t",dir=-1,type="",all=false,LIMIT=25;
    var tc={};M.forEach(function(r){if(r.y)tc[r.y]=(tc[r.y]||0)+1});
    var types=Object.keys(tc).sort(function(a,b){return tc[b]-tc[a]}).slice(0,6);
    [""].concat(types).forEach(function(t){
      var b=document.createElement("button");b.type="button";b.textContent=t||"All types";b.setAttribute("aria-pressed",t===""?"true":"false");
      b.addEventListener("click",function(){type=t;chips.querySelectorAll("button").forEach(function(x){x.setAttribute("aria-pressed",x===b?"true":"false")});draw()});
      chips.appendChild(b);
    });
    function cmp(a,b){
      var va=a[sortK],vb=b[sortK];
      if(sortK==="m")return dir*String(va).localeCompare(String(vb));
      if(va==null&&vb==null)return 0;if(va==null)return 1;if(vb==null)return -1;
      return dir*(va-vb);
    }
    function deltaCell(r){
      if(r.d==null)return '<span class="delta none">'+(r.t?"Too few tests":"No UK tests")+'</span>';
      var v=r.d,mag=Math.min(Math.abs(v),10)/10*32,less=v<0;
      var word=Math.abs(v)<0.5?"About the same":(less?"−":"+")+Math.abs(v).toFixed(1);
      return '<span class="delta'+(less?" less":"")+'" title="'+(less?"Fails less":"Fails more")+' than bikes its size at the same mileage, per 100 tests">'+word+'<i style="--l:'+(less?32-mag:32)+'px;--w:'+mag+'px;--c:'+(less?BLUE:INK)+'"></i></span>';
    }
    function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
    function draw(){
      var text=q.value.toLowerCase().replace(/[^a-z0-9]/g,"");
      var rows=M.filter(function(r){return(!type||r.y===type)&&(!text||(r.m+" "+r.cc).toLowerCase().replace(/[^a-z0-9]/g,"").indexOf(text)>=0)}).sort(cmp);
      var show=all||text?rows:rows.slice(0,LIMIT);
      tb.innerHTML=show.map(function(r){
        return '<tr><td><a href="/'+esc(r.s)+'/">'+esc(r.m)+'</a>'+(r.y?'<small>'+esc(r.y)+'</small>':'')+'</td><td class="r">'+(r.cc?r.cc+" cc":"")+'</td><td class="r">'+(r.t?fmt.format(r.t):"0")+'</td><td class="r">'+deltaCell(r)+'</td><td class="r">'+(r.r||"")+'</td><td class="r">'+(r.k?fmt.format(r.k):"")+'</td></tr>';
      }).join("")||'<tr><td colspan="6">No Yamaha model matches. Try a model name, like "MT-09", or an engine size, like "250".</td></tr>';
      count.textContent="Showing "+fmt.format(show.length)+" of "+fmt.format(rows.length)+" models";
      more.hidden=show.length>=rows.length;
      more.textContent="Show all "+fmt.format(rows.length)+" models";
    }
    document.querySelectorAll("#mtable thead th").forEach(function(th){
      th.querySelector("button").addEventListener("click",function(){
        var k=th.dataset.sort;if(sortK===k)dir=-dir;else{sortK=k;dir=k==="m"?1:(k==="d"?1:-1)}
        document.querySelectorAll("#mtable thead th").forEach(function(o){o.setAttribute("aria-sort",o===th?(dir===1?"ascending":"descending"):"none")});
        draw();
      });
    });
    q.addEventListener("input",draw);
    more.addEventListener("click",function(){all=true;draw()});
    draw();
  })();
}
})();
