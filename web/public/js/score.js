/* Hover and focus readout for the reliability ranking charts. Every value is also in the row and the table. */
(function(){
  var tip=null;
  function show(a,x,y){
    if(!tip){tip=document.createElement("div");tip.className="sr-tip";tip.setAttribute("aria-hidden","true");document.body.appendChild(tip)}
    var parts=(a.dataset.tip||"").split(" · ");
    tip.textContent="";
    var b=document.createElement("b");b.textContent=a.querySelector(".sr-name").firstChild.textContent.trim();tip.appendChild(b);
    var s=document.createElement("span");s.textContent=parts.join(" · ");tip.appendChild(s);
    tip.hidden=false;
    var w=tip.offsetWidth,h=tip.offsetHeight;
    tip.style.left=Math.min(innerWidth-w-8,Math.max(8,x+14))+"px";
    tip.style.top=Math.max(8,y-h-12)+"px";
  }
  function hide(){if(tip)tip.hidden=true}
  document.querySelectorAll(".sr-row").forEach(function(a){
    a.addEventListener("pointermove",function(e){show(a,e.clientX,e.clientY)});
    a.addEventListener("pointerleave",hide);
    a.addEventListener("focus",function(){var r=a.querySelector(".sr-track").getBoundingClientRect();show(a,r.left+r.width/2,r.top)});
    a.addEventListener("blur",hide);
  });
  addEventListener("scroll",hide,{passive:true});
})();
