/* motorcycleproblems.com, variant C ("The service book").
   Info pop-ups, model search, charts drawn from the page data, inspection sheet. */
(function () {
  "use strict";
  var SVGNS = "http://www.w3.org/2000/svg";
  var fmt = function (n) { return Number(n).toLocaleString("en-GB"); };
  var store = {
    get: function (k) { try { return JSON.parse(window.localStorage.getItem(k) || "null"); } catch (e) { return null; } },
    set: function (k, v) { try { window.localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* storage unavailable */ } },
    del: function (k) { try { window.localStorage.removeItem(k); } catch (e) { /* storage unavailable */ } }
  };

  /* ---------------- Info pop-ups ---------------- */
  var openPop = null;
  function closePop(returnFocus) {
    if (!openPop) return;
    openPop.pop.hidden = true;
    openPop.btn.setAttribute("aria-expanded", "false");
    if (returnFocus) openPop.btn.focus();
    openPop = null;
  }
  document.querySelectorAll(".info-btn").forEach(function (btn) {
    var pop = document.getElementById(btn.getAttribute("aria-controls"));
    if (!pop) return;
    btn.addEventListener("click", function (e) {
      e.stopPropagation();
      var isOpen = openPop && openPop.btn === btn;
      closePop(false);
      if (!isOpen) {
        pop.hidden = false;
        btn.setAttribute("aria-expanded", "true");
        openPop = { btn: btn, pop: pop };
      }
    });
    pop.addEventListener("click", function (e) { e.stopPropagation(); });
  });
  document.addEventListener("click", function () { closePop(false); });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape" && openPop) closePop(true); });

  /* ---------------- SVG helpers ---------------- */
  function el(name, attrs, text) {
    var n = document.createElementNS(SVGNS, name);
    for (var k in attrs) n.setAttribute(k, attrs[k]);
    if (text != null) n.textContent = text;
    return n;
  }
  var C = { blue: "#1d5fa6", grey: "#8a9095", greyText: "#5c6368", grid: "#e3eaf1", axis: "#a7bfd8", link: "#bfc6cc" };

  /* Visual 1: dot-and-line, one row per part, sorted by the model's rate. */
  function drawParts(box) {
    var data = [
      ["Lights and electrics", 8.8, 7.9],
      ["Reflectors", 3.8, 1.9],
      ["Wheels and bearings", 2.6, 3.9],
      ["Brakes", 2.1, 5.3],
      ["Suspension and steering", 1.2, 2.5]
    ].sort(function (a, b) { return b[1] - a[1]; });
    var W = Math.max(300, Math.round(box.clientWidth)), narrow = W < 560;
    var x0 = narrow ? 44 : 232, x1 = W - (narrow ? 48 : 56);
    var rowH = narrow ? 56 : 46, top = 6, H = top + data.length * rowH + 30;
    var x = function (v) { return x0 + (v / 10) * (x1 - x0); };
    var svg = el("svg", { viewBox: "0 0 " + W + " " + H, width: W, height: H, role: "presentation" });

    for (var t = 0; t <= 10; t += 2) {
      svg.appendChild(el("line", { x1: x(t), x2: x(t), y1: top, y2: H - 26, stroke: t === 0 ? C.axis : C.grid, "stroke-width": 1 }));
      svg.appendChild(el("text", { x: x(t), y: H - 8, "text-anchor": "middle", "class": "axis" }, t + "%"));
    }
    data.forEach(function (d, i) {
      var rt = top + i * rowH;
      var cy = narrow ? rt + 38 : rt + rowH / 2;
      if (narrow) svg.appendChild(el("text", { x: x0 - 40, y: rt + 17, "class": "row-label" }, d[0]));
      else svg.appendChild(el("text", { x: 0, y: cy + 5, "class": "row-label" }, d[0]));
      var lo = Math.min(d[1], d[2]), hi = Math.max(d[1], d[2]);
      svg.appendChild(el("line", { x1: x(lo), x2: x(hi), y1: cy, y2: cy, stroke: C.link, "stroke-width": 3, "stroke-linecap": "round" }));
      svg.appendChild(el("circle", { cx: x(d[2]), cy: cy, r: 6.5, fill: C.grey }));
      svg.appendChild(el("circle", { cx: x(d[1]), cy: cy, r: 7, fill: C.blue, stroke: "#fff", "stroke-width": 1.5 }));
      var mHigh = d[1] >= d[2];
      svg.appendChild(el("text", { x: x(d[1]) + (mHigh ? 12 : -12), y: cy + 4.5, "text-anchor": mHigh ? "start" : "end", "class": "v", fill: C.blue }, d[1].toFixed(1) + "%"));
      svg.appendChild(el("text", { x: x(d[2]) + (mHigh ? -12 : 12), y: cy + 4.5, "text-anchor": mHigh ? "end" : "start", "class": "v", fill: C.greyText }, d[2].toFixed(1) + "%"));
    });
    box.replaceChildren(svg);
  }

  /* Visual 2: two lines over miles on the clock. */
  function drawMiles(box) {
    var bands = [
      [["Under", "5,000"], 7.6, 9.5],
      [["5,000 to", "10,000"], 11.3, 11.7],
      [["10,000 to", "20,000"], 15.8, 15.6],
      [["20,000 to", "40,000"], 21.3, 20.5],
      [["Over", "40,000"], 24.0, 22.7]
    ];
    var W = Math.max(300, Math.round(box.clientWidth)), narrow = W < 560;
    var padL = 40, padR = 12, padT = 18, padB = narrow ? 74 : 60, H = narrow ? 320 : 340;
    var slot = (W - padL - padR) / bands.length, oneLine = slot > 118;
    var px = function (i) { return padL + slot * (i + 0.5); };
    var py = function (v) { return padT + (1 - v / 30) * (H - padT - padB); };
    var svg = el("svg", { viewBox: "0 0 " + W + " " + H, width: W, height: H, role: "presentation" });

    [0, 10, 20, 30].forEach(function (t) {
      svg.appendChild(el("line", { x1: padL, x2: W - padR, y1: py(t), y2: py(t), stroke: t === 0 ? C.axis : C.grid, "stroke-width": 1 }));
      svg.appendChild(el("text", { x: padL - 8, y: py(t) + 4, "text-anchor": "end", "class": "axis" }, t + "%"));
    });
    bands.forEach(function (b, i) {
      var tx = el("text", { x: px(i), y: py(0) + 22, "text-anchor": "middle", "class": "axis" });
      if (oneLine) tx.textContent = b[0].join(" ");
      else {
        tx.appendChild(el("tspan", { x: px(i), dy: 0 }, b[0][0]));
        tx.appendChild(el("tspan", { x: px(i), dy: 15 }, b[0][1]));
      }
      svg.appendChild(tx);
    });
    svg.appendChild(el("text", { x: padL + (W - padL - padR) / 2, y: H - 6, "text-anchor": "middle", "class": "axis" }, "Miles on the clock at the test"));

    function line(idx, color, width) {
      var pts = bands.map(function (b, i) { return px(i) + "," + py(b[idx]); }).join(" ");
      svg.appendChild(el("polyline", { points: pts, fill: "none", stroke: color, "stroke-width": width, "stroke-linejoin": "round", "stroke-linecap": "round" }));
    }
    line(2, C.grey, 2.5);
    line(1, C.blue, 3);
    bands.forEach(function (b, i) {
      svg.appendChild(el("circle", { cx: px(i), cy: py(b[2]), r: 5, fill: C.grey, stroke: "#fff", "stroke-width": 1.5 }));
      svg.appendChild(el("circle", { cx: px(i), cy: py(b[1]), r: 5.5, fill: C.blue, stroke: "#fff", "stroke-width": 1.5 }));
      var mHigh = b[1] >= b[2];
      svg.appendChild(el("text", { x: px(i), y: py(b[1]) + (mHigh ? -11 : 20), "text-anchor": "middle", "class": "v", fill: C.blue }, b[1].toFixed(1) + "%"));
      svg.appendChild(el("text", { x: px(i), y: py(b[2]) + (mHigh ? 20 : -11), "text-anchor": "middle", "class": "v", fill: C.greyText }, b[2].toFixed(1) + "%"));
    });
    box.replaceChildren(svg);
  }

  function mount(id, draw) {
    var box = document.getElementById(id);
    if (!box) return;
    var last = 0;
    var go = function () { var w = Math.round(box.clientWidth); if (w && w !== last) { last = w; draw(box); } };
    go();
    if ("ResizeObserver" in window) new ResizeObserver(go).observe(box);
    else window.addEventListener("resize", go);
  }
  mount("chart-parts", drawParts);
  mount("chart-miles", drawMiles);

  /* ---------------- Inspection sheet ---------------- */
  var sheet = document.getElementById("inspection-sheet");
  if (sheet) {
    var key = sheet.getAttribute("data-key");
    var fields = sheet.querySelectorAll("input");
    var doneOut = sheet.querySelector("[data-done]");
    var count = function () {
      doneOut.textContent = sheet.querySelectorAll('input[type="checkbox"]:checked').length;
    };
    var saved = store.get(key) || {};
    fields.forEach(function (f) {
      if (!(f.name in saved)) return;
      if (f.type === "checkbox") f.checked = !!saved[f.name]; else f.value = saved[f.name];
    });
    count();
    var save = function () {
      var s = {};
      fields.forEach(function (f) { s[f.name] = f.type === "checkbox" ? f.checked : f.value; });
      store.set(key, s);
      count();
    };
    sheet.addEventListener("change", save);
    sheet.addEventListener("input", save);
    sheet.querySelector("[data-clear]").addEventListener("click", function () {
      fields.forEach(function (f) { if (f.type === "checkbox") f.checked = false; else f.value = ""; });
      store.del(key);
      count();
    });
    sheet.querySelector("[data-print]").addEventListener("click", function () {
      document.documentElement.classList.add("print-sheet");
      window.print();
    });
    window.addEventListener("afterprint", function () { document.documentElement.classList.remove("print-sheet"); });
  }

  /* ---------------- Model search (home) ---------------- */
  var input = document.getElementById("model-input");
  if (input && window.MODELS) {
    var list = document.getElementById("model-results");
    var status = document.querySelector(".search-status");
    var form = input.form;
    var PAGES = { "Yamaha MT-07": "mt-07.html" };
    var norm = function (s) { return s.toLowerCase().replace(/[^a-z0-9]/g, ""); };
    var INDEX = window.MODELS.map(function (m) {
      return { m: m, k: norm(m[0]), model: norm(m[0].split(" ").slice(1).join(" ")) };
    });
    var items = [], active = -1;

    var find = function (q) {
      var k = norm(q);
      if (k.length < 2) return [];
      var starts = [], inside = [];
      INDEX.forEach(function (e) {
        if (e.k.indexOf(k) === 0 || e.model.indexOf(k) === 0) starts.push(e.m);
        else if (e.k.indexOf(k) > 0) inside.push(e.m);
      });
      var byTests = function (a, b) { return b[1] - a[1]; };
      return starts.sort(byTests).concat(inside.sort(byTests)).slice(0, 7);
    };
    var close = function () { list.hidden = true; input.setAttribute("aria-expanded", "false"); input.removeAttribute("aria-activedescendant"); active = -1; };
    var paint = function () {
      [].forEach.call(list.children, function (li, i) {
        li.setAttribute("aria-selected", i === active ? "true" : "false");
        if (i === active) { input.setAttribute("aria-activedescendant", li.id); li.scrollIntoView({ block: "nearest" }); }
      });
    };
    var choose = function (m) {
      if (PAGES[m[0]]) { window.location.href = PAGES[m[0]]; return; }
      input.value = m[0];
      close();
      status.textContent = m[0] + ": the page is coming soon. " + fmt(m[1]) + " UK inspections, " + fmt(m[2]) + " US complaints, " + fmt(m[3]) + " recall notices on file.";
    };
    var render = function () {
      items = find(input.value);
      list.replaceChildren();
      active = -1;
      if (!input.value.trim() || norm(input.value).length < 2) { close(); status.textContent = ""; return; }
      if (!items.length) {
        var none = document.createElement("li");
        none.className = "r-empty"; none.setAttribute("role", "option"); none.setAttribute("aria-disabled", "true"); none.id = "opt-none";
        none.textContent = "No model by that name in the catalogue. Try the make and model, e.g. Suzuki SV650.";
        list.appendChild(none);
      }
      items.forEach(function (m, i) {
        var li = document.createElement("li");
        li.id = "opt-" + i; li.setAttribute("role", "option"); li.setAttribute("aria-selected", "false");
        var page = PAGES[m[0]];
        var row = document.createElement(page ? "a" : "div");
        if (page) { row.href = page; row.tabIndex = -1; } else row.className = "soon";
        row.innerHTML =
          '<span class="r-name"><span></span><span class="r-status' + (page ? " open" : "") + '">' + (page ? "Open the page" : "Page coming soon") + "</span></span>" +
          '<span class="r-counts"><span><b>' + fmt(m[1]) + "</b> UK inspections</span><span><b>" + fmt(m[2]) + "</b> US complaints</span><span><b>" + fmt(m[3]) + "</b> recall notices</span></span>";
        row.querySelector(".r-name span").textContent = m[0];
        row.addEventListener("mousedown", function (e) { e.preventDefault(); });
        row.addEventListener("click", function (e) { if (!page) { e.preventDefault(); choose(m); } });
        li.appendChild(row);
        list.appendChild(li);
      });
      list.hidden = false;
      input.setAttribute("aria-expanded", "true");
      status.textContent = items.length ? items.length + " models found. Use the arrow keys to move through them." : "No model found.";
    };
    input.addEventListener("input", render);
    input.addEventListener("focus", function () { if (input.value) render(); });
    input.addEventListener("blur", function () { setTimeout(close, 120); });
    input.addEventListener("keydown", function (e) {
      if (list.hidden && (e.key === "ArrowDown" || e.key === "ArrowUp")) { render(); }
      if (!items.length) return;
      if (e.key === "ArrowDown") { e.preventDefault(); active = (active + 1) % items.length; paint(); }
      else if (e.key === "ArrowUp") { e.preventDefault(); active = (active - 1 + items.length) % items.length; paint(); }
      else if (e.key === "Escape") { close(); }
      else if (e.key === "Enter" && active >= 0) { e.preventDefault(); choose(items[active]); }
    });
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      if (!items.length) render();
      if (items.length) choose(items[active >= 0 ? active : 0]);
      else input.focus();
    });
  }
})();
