/* The Board: search, info pop-ups, buyer's checklist, brand index.
   window.MODELS = [[name, ukMotTests, usComplaints, recallNotices], ...] from models.js. */
(function () {
  "use strict";

  var MODELS = window.MODELS || [];
  var LIVE = { "Yamaha MT-07": "mt-07.html" };
  function fmt(n) { return Number(n).toLocaleString("en-GB"); }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function norm(s) { return s.toLowerCase().replace(/[^a-z0-9]/g, ""); }

  /* ---------- Search ---------- */

  var INDEX = MODELS.map(function (m) {
    return { m: m, k: norm(m[0]), model: norm(m[0].split(" ").slice(1).join(" ")) };
  });

  function find(q, max) {
    var k = norm(q);
    if (k.length < 2) return [];
    var starts = [], inside = [];
    for (var i = 0; i < INDEX.length; i++) {
      var e = INDEX[i];
      if (e.k.indexOf(k) === 0 || e.model.indexOf(k) === 0) starts.push(e.m);
      else if (e.k.indexOf(k) > 0) inside.push(e.m);
    }
    var byTests = function (a, b) { return b[1] - a[1]; };
    return starts.sort(byTests).concat(inside.sort(byTests)).slice(0, max || 8);
  }

  function setupSearch(root) {
    var input = root.querySelector("input[type=search]");
    var box = root.querySelector(".results");
    var list = box.querySelector("[role=listbox]");
    var out = document.getElementById(root.getAttribute("data-out"));
    var compact = root.hasAttribute("data-compact");
    var items = [], active = -1;

    function close() { box.hidden = true; input.setAttribute("aria-expanded", "false"); input.removeAttribute("aria-activedescendant"); active = -1; }
    function paint() {
      [].forEach.call(list.children, function (li, i) {
        li.setAttribute("aria-selected", i === active ? "true" : "false");
        if (i === active) { input.setAttribute("aria-activedescendant", li.id); li.scrollIntoView({ block: "nearest" }); }
      });
    }
    function choose(m) {
      input.value = m[0];
      close();
      if (LIVE[m[0]]) { window.location.href = LIVE[m[0]]; return; }
      var msg = "<strong>" + esc(m[0]) + "</strong>: the model page is coming soon. On file now: " +
        fmt(m[1]) + " UK inspections, " + fmt(m[2]) + " US owner complaints, " + fmt(m[3]) + " recall notices.";
      if (out) { out.innerHTML = msg; out.hidden = false; }
      else { input.setCustomValidity(""); }
    }
    function render() {
      if (out) out.hidden = true;
      items = find(input.value, compact ? 6 : 8);
      list.innerHTML = "";
      items.forEach(function (m, i) {
        var li = document.createElement("li");
        li.id = list.id + "-o" + i;
        li.setAttribute("role", "option");
        li.setAttribute("aria-selected", "false");
        var state = LIVE[m[0]] ? '<span class="page-state live">Model page open</span>' : '<span class="page-state">Page coming soon</span>';
        if (compact) {
          li.innerHTML = '<span class="name">' + esc(m[0]) + state + '</span><span class="n">' + fmt(m[1]) + ' <small>UK inspections</small></span>';
        } else {
          li.innerHTML = '<span class="name">' + esc(m[0]) + state + "</span>" +
            '<span class="n">' + fmt(m[1]) + " <small>UK inspections</small></span>" +
            '<span class="n">' + fmt(m[2]) + " <small>US complaints</small></span>" +
            '<span class="n">' + fmt(m[3]) + " <small>recall notices</small></span>";
        }
        li.addEventListener("mousedown", function (e) { e.preventDefault(); choose(m); });
        list.appendChild(li);
      });
      var empty = box.querySelector(".is-empty");
      if (empty) empty.remove();
      if (!items.length && norm(input.value).length > 1) {
        var none = document.createElement("p");
        none.className = "is-empty";
        none.textContent = "No model by that name in the search yet. Try the make and model, like Honda CB500F.";
        box.appendChild(none);
      }
      var head = box.querySelector(".results-head");
      if (head) head.hidden = !items.length;
      box.hidden = !(items.length || norm(input.value).length > 1);
      input.setAttribute("aria-expanded", box.hidden ? "false" : "true");
      active = -1;
      var status = root.querySelector("[role=status]");
      if (status) status.textContent = items.length ? items.length + " models found. Use the arrow keys to pick one." : (norm(input.value).length > 1 ? "No models found." : "");
    }

    input.setAttribute("role", "combobox");
    input.setAttribute("aria-autocomplete", "list");
    input.setAttribute("aria-expanded", "false");
    input.setAttribute("aria-controls", list.id);
    input.addEventListener("input", render);
    input.addEventListener("focus", function () { if (norm(input.value).length > 1) render(); });
    input.addEventListener("keydown", function (e) {
      if (box.hidden) { if (e.key === "ArrowDown") render(); return; }
      if (e.key === "ArrowDown") { active = Math.min(items.length - 1, active + 1); paint(); e.preventDefault(); }
      else if (e.key === "ArrowUp") { active = Math.max(0, active - 1); paint(); e.preventDefault(); }
      else if (e.key === "Escape") { close(); e.preventDefault(); }
    });
    input.addEventListener("blur", function () { setTimeout(close, 150); });
    root.querySelector("form").addEventListener("submit", function (e) {
      e.preventDefault();
      var pick = items[active >= 0 ? active : 0] || find(input.value)[0];
      if (pick) choose(pick);
      else if (out) { out.textContent = "Type a make and model first, like Yamaha MT-07 or SV650."; out.hidden = false; input.focus(); }
    });
  }
  document.querySelectorAll("[data-search]").forEach(setupSearch);

  /* ---------- Keep model names like MT-07 from breaking at the hyphen ---------- */

  document.querySelectorAll("main h1, main h2, main h3, .prose, .subforum p, .grid, .post").forEach(function (root) {
    var walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT), nodes = [], n;
    while ((n = walker.nextNode())) if (/\b[A-Z]{2,3}-\d{2,3}s?\b/.test(n.nodeValue)) nodes.push(n);
    nodes.forEach(function (t) {
      var frag = document.createDocumentFragment();
      t.nodeValue.split(/(\b[A-Z]{2,3}-\d{2,3}s?\b)/).forEach(function (part, i) {
        if (i % 2) { var s = document.createElement("span"); s.className = "nb"; s.textContent = part; frag.appendChild(s); }
        else if (part) frag.appendChild(document.createTextNode(part));
      });
      t.parentNode.replaceChild(frag, t);
    });
  });

  /* ---------- Info pop-ups ---------- */

  var openPop = null;
  function closePop(returnFocus) {
    if (!openPop) return;
    openPop.btn.setAttribute("aria-expanded", "false");
    openPop.pop.hidden = true;
    if (returnFocus) openPop.btn.focus();
    openPop = null;
  }
  document.querySelectorAll(".info-btn").forEach(function (btn) {
    var pop = document.getElementById(btn.getAttribute("aria-controls"));
    btn.addEventListener("click", function (e) {
      e.stopPropagation();
      var wasOpen = openPop && openPop.btn === btn;
      closePop(false);
      if (!wasOpen) { pop.hidden = false; btn.setAttribute("aria-expanded", "true"); openPop = { btn: btn, pop: pop }; }
    });
  });
  document.addEventListener("click", function (e) { if (openPop && !openPop.pop.contains(e.target)) closePop(false); });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape" && openPop) closePop(true); });

  /* ---------- Buyer's checklist (persists per browser) ---------- */

  var chk = document.querySelector("[data-checklist]");
  if (chk) {
    var key = "mp-checklist-" + chk.getAttribute("data-checklist");
    var boxes = [].slice.call(chk.querySelectorAll("input[type=checkbox]"));
    var count = chk.querySelector("[data-count]");
    var clear = chk.querySelector("[data-clear]");
    var saved = [];
    try { saved = JSON.parse(localStorage.getItem(key) || "[]") || []; } catch (e) { saved = []; }
    function sync(save) {
      var done = [];
      boxes.forEach(function (b, i) {
        b.closest("li").classList.toggle("is-done", b.checked);
        if (b.checked) done.push(i);
      });
      count.textContent = done.length + " of " + boxes.length + " checked";
      clear.disabled = !done.length;
      if (save) { try { localStorage.setItem(key, JSON.stringify(done)); } catch (e) { /* storage blocked: ticks last for this visit */ } }
    }
    boxes.forEach(function (b, i) {
      b.checked = saved.indexOf(i) > -1;
      b.addEventListener("change", function () { sync(true); });
    });
    clear.addEventListener("click", function () { boxes.forEach(function (b) { b.checked = false; }); sync(true); boxes[0].focus(); });
    sync(false);
  }

  /* ---------- Brand index (home) ---------- */

  var brandBody = document.getElementById("brand-rows");
  if (brandBody && MODELS.length) {
    var MULTI = ["Moto Guzzi", "Big Dog", "American IronHorse", "Royal Enfield", "Royal Alloy", "MV Agusta"];
    var brandOf = function (n) {
      for (var i = 0; i < MULTI.length; i++) if (n.indexOf(MULTI[i] + " ") === 0) return MULTI[i];
      return n.split(" ")[0];
    };
    var B = {};
    MODELS.forEach(function (m) {
      var b = brandOf(m[0]);
      if (!B[b]) B[b] = { name: b, models: 0, mot: 0, us: 0, list: [] };
      B[b].models++; B[b].mot += m[1]; B[b].us += m[2]; B[b].list.push(m);
    });
    var brands = Object.keys(B).map(function (k) { return B[k]; }).sort(function (a, b) { return b.mot - a.mot; });
    var slug = function (s) { return "/" + s.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/(^-|-$)/g, "") + "/"; };
    var icon = document.getElementById("tpl-brand-icon").innerHTML;
    var shown = 12;
    var draw = function () {
      brandBody.innerHTML = brands.slice(0, shown).map(function (b) {
        var top = b.list.slice().sort(function (x, y) { return y[1] - x[1]; }).slice(0, 3)
          .map(function (m) { return esc(m[0].slice(b.name.length + 1)); }).join(", ");
        return "<tr><td class=\"forum-icon\" aria-hidden=\"true\">" + icon + "</td>" +
          "<th scope=\"row\"><a class=\"forum-name\" href=\"" + slug(b.name) + "\">" + esc(b.name) + "</a>" +
          "<span class=\"forum-sub\">Most inspected: " + top + "</span></th>" +
          "<td class=\"num hide-sm\">" + fmt(b.models) + "</td>" +
          "<td class=\"num\">" + fmt(b.mot) + "</td>" +
          "<td class=\"num\">" + fmt(b.us) + "</td></tr>";
      }).join("");
    };
    draw();
    var more = document.getElementById("brand-more");
    var note = document.getElementById("brand-note");
    note.textContent = "Showing " + shown + " of " + brands.length + " brands in the search, most inspected first.";
    more.addEventListener("click", function () {
      var all = shown < brands.length;
      shown = all ? brands.length : 12;
      draw();
      more.textContent = all ? "Show the top 12 only" : "Show all " + brands.length + " brands";
      more.setAttribute("aria-expanded", all ? "true" : "false");
      note.textContent = "Showing " + shown + " of " + brands.length + " brands in the search, most inspected first.";
    });
    more.textContent = "Show all " + brands.length + " brands";
  }
})();
