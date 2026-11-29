/* Shared behaviour for variant A: info pop-ups, running head, thumb index, charts. */
(function () {
  "use strict";

  /* ---------- Info pop-ups ---------- */
  var openBtn = null;
  function closePop(focusBack) {
    if (!openBtn) return;
    var pop = document.getElementById(openBtn.getAttribute("aria-controls"));
    if (pop) pop.hidden = true;
    openBtn.setAttribute("aria-expanded", "false");
    if (focusBack) openBtn.focus();
    openBtn = null;
  }
  function place(btn, pop) {
    pop.style.left = ""; pop.style.right = "-8px";
    var r = pop.getBoundingClientRect();
    if (r.left < 12) { pop.style.right = "auto"; pop.style.left = "-8px"; }
    r = pop.getBoundingClientRect();
    if (r.right > window.innerWidth - 12) {
      pop.style.left = (parseFloat(getComputedStyle(pop).left) - (r.right - window.innerWidth + 12)) + "px";
    }
  }
  document.querySelectorAll(".info__btn").forEach(function (btn) {
    btn.addEventListener("click", function (e) {
      e.stopPropagation();
      var was = openBtn === btn;
      closePop(false);
      if (was) return;
      var pop = document.getElementById(btn.getAttribute("aria-controls"));
      pop.hidden = false;
      btn.setAttribute("aria-expanded", "true");
      openBtn = btn;
      place(btn, pop);
    });
  });
  document.addEventListener("click", function (e) {
    if (openBtn && !e.target.closest(".info__pop")) closePop(false);
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && openBtn) closePop(true);
  });

  /* ---------- Running head + thumb index ---------- */
  var span = document.getElementById("rhead-span");
  var ref = document.getElementById("rhead-ref");
  var secs = [].slice.call(document.querySelectorAll("[data-guide]"));
  if (span && secs.length && "IntersectionObserver" in window) {
    var links = [].slice.call(document.querySelectorAll(".thumb a"));
    var current = null;
    var base = span.textContent, baseRef = ref ? ref.textContent : "";
    var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    var set = function (sec) {
      if (sec === current) return;
      current = sec;
      var text = sec ? sec.getAttribute("data-guide") : base;
      var code = sec ? sec.getAttribute("data-ref") : baseRef;
      var apply = function () {
        span.textContent = text;
        if (ref) ref.textContent = code;
        span.classList.remove("is-turning");
      };
      if (reduce) apply();
      else { span.classList.add("is-turning"); setTimeout(apply, 140); }
      links.forEach(function (a) {
        if (sec && a.getAttribute("href") === "#" + sec.id) a.setAttribute("aria-current", "true");
        else a.removeAttribute("aria-current");
      });
    };
    var visible = new Map();
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { visible.set(en.target, en.isIntersecting); });
      var pick = null;
      secs.forEach(function (s) { if (visible.get(s)) pick = s; });
      if (!pick) {
        // between sections: keep the last section whose top is above the reading line
        var line = window.innerHeight * 0.35;
        secs.forEach(function (s) { if (s.getBoundingClientRect().top < line) pick = s; });
      }
      set(pick);
    }, { rootMargin: "-30% 0px -60% 0px", threshold: 0 });
    secs.forEach(function (s) { io.observe(s); });
  }

  /* ---------- Charts (inline SVG drawn from data) ---------- */
  var NS = "http://www.w3.org/2000/svg";
  var C = { blue: "#1d5fa6", blueInk: "#164d88", grey: "#8f969e", greyText: "#5a6169", line: "#bcc1c7", rule: "#e3e6e9", ink: "#101317" };
  function el(name, attrs, text) {
    var n = document.createElementNS(NS, name);
    for (var k in attrs) n.setAttribute(k, attrs[k]);
    if (text != null) n.textContent = text;
    return n;
  }
  function pct(v) { return v.toFixed(1) + "%"; }

  function keyMark(g, x, y, n) {
    g.appendChild(el("circle", { cx: x, cy: y, r: 9.5, fill: "#fff", stroke: C.ink, "stroke-width": 1.25 }));
    g.appendChild(el("text", { x: x, y: y + 4, "text-anchor": "middle", "font-family": "JetBrains Mono, monospace", "font-size": 11, fill: C.ink }, String(n)));
  }

  function dotChart(host) {
    var data = JSON.parse(host.getAttribute("data-rows"));
    var W = Math.max(280, host.clientWidth);
    var narrow = W < 560;
    var max = +host.getAttribute("data-max") || 10;
    var rowH = narrow ? 64 : 46;
    var top = 8, axisH = 30;
    var labelW = narrow ? 0 : 210;
    var L = labelW + (narrow ? 50 : 60), R = W - 44;
    var H = top + data.length * rowH + axisH;
    var x = function (v) { return L + (v / max) * (R - L); };
    var svg = el("svg", { width: W, height: H, viewBox: "0 0 " + W + " " + H, role: "img", "aria-labelledby": host.getAttribute("data-label") });
    var grid = el("g", {});
    for (var t = 0; t <= max; t += 2) {
      if (narrow) {
        if (t === 0) continue;
        data.forEach(function (d, i) {
          var yl = top + i * rowH + 42;
          grid.appendChild(el("line", { x1: x(t), x2: x(t), y1: yl - 12, y2: yl + 12, stroke: t === 0 ? C.ink : C.rule, "stroke-width": 1 }));
        });
      } else
      grid.appendChild(el("line", { x1: x(t), x2: x(t), y1: top, y2: H - axisH + 4, stroke: t === 0 ? C.ink : C.rule, "stroke-width": 1 }));
      grid.appendChild(el("text", { x: x(t), y: H - 8, "text-anchor": "middle", "font-size": 13, fill: C.greyText }, t + "%"));
    }
    svg.appendChild(grid);
    data.forEach(function (d, i) {
      var g = el("g", {});
      var y0 = top + i * rowH;
      var yLine = narrow ? y0 + 42 : y0 + rowH / 2;
      if (narrow) {
        keyMark(g, 11, y0 + 14, i + 1);
        g.appendChild(el("text", { x: 28, y: y0 + 19, "font-size": 15.5, "font-weight": 600, fill: C.ink }, d[0]));
      } else {
        keyMark(g, 11, yLine, i + 1);
        g.appendChild(el("text", { x: 28, y: yLine + 5, "font-size": 16, "font-weight": 600, fill: C.ink }, d[0]));
      }
      var a = d[1], b = d[2];
      g.appendChild(el("line", { x1: x(Math.min(a, b)), x2: x(Math.max(a, b)), y1: yLine, y2: yLine, stroke: C.line, "stroke-width": 3 }));
      g.appendChild(el("circle", { cx: x(b), cy: yLine, r: 6.5, fill: C.grey }));
      g.appendChild(el("circle", { cx: x(a), cy: yLine, r: 6.5, fill: C.blue }));
      var aRight = a >= b;
      g.appendChild(el("text", { class: "v", x: x(a) + (aRight ? 12 : -12), y: yLine + 4.5, "text-anchor": aRight ? "start" : "end", fill: C.blueInk, "font-weight": 500 }, pct(a)));
      g.appendChild(el("text", { class: "v", x: x(b) + (aRight ? -12 : 12), y: yLine + 4.5, "text-anchor": aRight ? "end" : "start", fill: C.greyText }, pct(b)));
      svg.appendChild(g);
    });
    host.innerHTML = "";
    host.appendChild(svg);
  }

  function lineChart(host) {
    var data = JSON.parse(host.getAttribute("data-rows"));
    var W = Math.max(280, host.clientWidth);
    var narrow = W < 560;
    var max = +host.getAttribute("data-max") || 30;
    var H = narrow ? 300 : 330;
    var L = 38, R = W - 8, T = 18, B = narrow ? 78 : 62;
    var n = data.length, band = (R - L) / n;
    var x = function (i) { return L + band * (i + 0.5); };
    var y = function (v) { return T + (1 - v / max) * (H - T - B); };
    var svg = el("svg", { width: W, height: H, viewBox: "0 0 " + W + " " + H, role: "img", "aria-labelledby": host.getAttribute("data-label") });
    for (var t = 0; t <= max; t += 10) {
      svg.appendChild(el("line", { x1: L, x2: R, y1: y(t), y2: y(t), stroke: t === 0 ? C.ink : C.rule, "stroke-width": 1 }));
      svg.appendChild(el("text", { x: L - 8, y: y(t) + 4, "text-anchor": "end", "font-size": 13, fill: C.greyText }, t + "%"));
    }
    data.forEach(function (d, i) {
      var parts = narrow ? d[0].split("|") : [d[0].replace("|", " ")];
      parts.forEach(function (p, j) {
        svg.appendChild(el("text", { x: x(i), y: H - B + 20 + j * 15, "text-anchor": "middle", "font-size": narrow ? 13 : 14, fill: C.ink }, p));
      });
    });
    svg.appendChild(el("text", { x: L + (R - L) / 2, y: H - 6, "text-anchor": "middle", "font-size": 14, "font-weight": 600, fill: C.ink }, host.getAttribute("data-xlabel")));
    function series(idx, color, w) {
      var pts = data.map(function (d, i) { return x(i) + "," + y(d[idx]); }).join(" ");
      svg.appendChild(el("polyline", { points: pts, fill: "none", stroke: color, "stroke-width": w, "stroke-linejoin": "round", "stroke-linecap": "round" }));
    }
    series(2, C.grey, 2.5);
    series(1, C.blue, 3);
    data.forEach(function (d, i) {
      var a = d[1], b = d[2], aUp = a >= b;
      svg.appendChild(el("circle", { cx: x(i), cy: y(b), r: 5, fill: C.grey, stroke: "#fff", "stroke-width": 1.5 }));
      svg.appendChild(el("circle", { cx: x(i), cy: y(a), r: 5.5, fill: C.blue, stroke: "#fff", "stroke-width": 1.5 }));
      svg.appendChild(el("text", { class: "v", x: x(i), y: y(a) + (aUp ? -12 : 20), "text-anchor": "middle", fill: C.blueInk, "font-weight": 500 }, pct(a)));
      svg.appendChild(el("text", { class: "v", x: x(i), y: y(b) + (aUp ? 20 : -12), "text-anchor": "middle", fill: C.greyText }, pct(b)));
    });
    host.innerHTML = "";
    host.appendChild(svg);
  }

  var charts = [].slice.call(document.querySelectorAll("[data-chart]"));
  function drawAll() {
    charts.forEach(function (h) {
      if (h.getAttribute("data-chart") === "dots") dotChart(h); else lineChart(h);
    });
  }
  if (charts.length) {
    drawAll();
    var lastW = window.innerWidth, raf = 0;
    window.addEventListener("resize", function () {
      if (window.innerWidth === lastW) return;
      lastW = window.innerWidth;
      cancelAnimationFrame(raf);
      raf = requestAnimationFrame(drawAll);
    });
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(drawAll);
  }
})();
