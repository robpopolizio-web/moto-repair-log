/* Model search shared by the three landing variants.
   Real data: window.MODELS = [[name, ukInspections, usComplaints, recallsOnFile], ...] from data/catalog.sqlite.
   DETAIL holds real per-model figures (UK MOT 2005-2025, NHTSA) for the example models.
   Model pages are not live yet, so a pick prints a preview of what the page will hold. */
(function () {
  "use strict";
  var fmt = function (n) { return Number(n).toLocaleString("en-GB"); };

  var DETAIL = {
    "Yamaha MT-07": {
      fail: 13.5, cls: 16.4, clsName: "501 to 900 cc bikes",
      miles: [["under 5k", 7.6], ["5-10k", 11.3], ["10-20k", 15.8], ["20-40k", 21.3], ["40k+", 24.0]],
      parts: "reflectors (3.8%), headlight (3.1%), tyres (1.7%)",
      recall: "2018: chain guard bolts can loosen (NHTSA 18V483000)"
    },
    "Suzuki SV650": {
      fail: 18.8, cls: 16.4, clsName: "501 to 900 cc bikes",
      miles: [["under 5k", 9.5], ["5-10k", 12.8], ["10-20k", 17.9], ["20-40k", 23.5], ["40k+", 27.0]],
      parts: "headlight (3.5%), tyres (3.4%), reflectors (2.4%), brake performance (2.2%)",
      recall: "2000: air pockets near the oil pump inlet (NHTSA 00V009000)"
    },
    "Kawasaki Z900": {
      fail: 9.8, cls: 12.6, clsName: "bikes over 900 cc",
      miles: [["under 5k", 6.7], ["5-10k", 10.6], ["10-20k", 13.0], ["20-40k", 16.8]],
      parts: "reflectors (3.7%), headlight (2.4%), tyres (1.2%)",
      recall: "2017-18: rear shock mount holes can elongate (NHTSA 17V703000)"
    },
    "Triumph Street Triple": {
      fail: 12.1, cls: 16.4, clsName: "501 to 900 cc bikes",
      miles: [["under 5k", 7.1], ["5-10k", 10.1], ["10-20k", 13.3], ["20-40k", 18.1], ["40k+", 23.7]],
      parts: "headlight (2.4%), reflectors (2.0%), tyres (1.5%), horn (1.5%)",
      recall: "2006-09: regulator/rectifier can overheat (NHTSA 12V445000)"
    }
  };

  function norm(s) { return s.toLowerCase().replace(/[^a-z0-9]/g, ""); }
  var INDEX = (window.MODELS || []).map(function (m) { return { m: m, k: norm(m[0]) }; });

  function find(q) {
    var k = norm(q);
    if (k.length < 2) return [];
    var starts = [], inside = [];
    for (var i = 0; i < INDEX.length && starts.length + inside.length < 60; i++) {
      var e = INDEX[i], at = e.k.indexOf(k);
      if (at < 0) {
        var model = norm(e.m[0].split(" ").slice(1).join(" "));   // "mt07" finds "Yamaha MT-07"
        at = model.indexOf(k) === 0 ? 1 : -1;
      }
      if (at === 0 || at === 1) starts.push(e.m); else if (at > 0) inside.push(e.m);
    }
    return starts.concat(inside).slice(0, 7);
  }

  function report(m) {
    var name = m[0], d = DETAIL[name], parts = [];
    parts.push("<strong>" + name + "</strong>: " + fmt(m[1]) + " UK inspections, " + fmt(m[2]) +
      " US owner complaints, " + fmt(m[3]) + " recalls and safety alerts on file.");
    if (d) {
      parts.push(d.fail + "% failed their MOT first time, against " + d.cls + "% for " + d.clsName + ".");
      parts.push("Failures by mileage: " + d.miles.map(function (x) { return x[0] + " mi " + x[1] + "%"; }).join(", ") + ".");
      parts.push("Most common fails: " + d.parts + ".");
      parts.push("Recall: " + d.recall + ".");
    }
    parts.push("The full " + name + " page is being built. Search works on every model now; pages open soon.");
    return parts;
  }

  window.MotoSearch = function (root, opts) {
    opts = opts || {};
    var input = root.querySelector("input"), list = root.querySelector("[role=listbox]"),
        out = root.querySelector("output"), form = root.querySelector("form") || root, active = -1, items = [];
    if (!input || !list) return;

    function close() { list.hidden = true; input.setAttribute("aria-expanded", "false"); active = -1; }
    function paint() {
      [].forEach.call(list.children, function (li, i) {
        li.setAttribute("aria-selected", i === active ? "true" : "false");
        if (i === active) input.setAttribute("aria-activedescendant", li.id);
      });
    }
    function choose(m) {
      input.value = m[0];
      close();
      if (out) {
        var lines = report(m);
        out.innerHTML = (opts.render ? opts.render(lines, m) : "<p>" + lines.join(" ") + "</p>");
        out.hidden = false;
        out.classList.remove("is-printing"); void out.offsetWidth; out.classList.add("is-printing");
      }
      if (opts.onChoose) opts.onChoose(m);
    }
    input.setAttribute("role", "combobox");
    input.setAttribute("aria-autocomplete", "list");
    input.setAttribute("aria-expanded", "false");
    input.setAttribute("aria-controls", list.id);
    input.addEventListener("input", function () {
      items = find(input.value);
      list.innerHTML = "";
      items.forEach(function (m, i) {
        var li = document.createElement("li");
        li.id = list.id + "-o" + i;
        li.setAttribute("role", "option");
        li.innerHTML = "<span>" + m[0] + "</span><small>" + fmt(m[1]) + " inspections</small>";
        li.addEventListener("mousedown", function (e) { e.preventDefault(); choose(m); });
        list.appendChild(li);
      });
      if (!items.length && input.value.trim().length > 1) {
        var none = document.createElement("li");
        none.className = "is-empty";
        none.textContent = "No model by that name yet. Try the make and model, like “Honda CB500F”.";
        list.appendChild(none);
      }
      list.hidden = !list.children.length;
      input.setAttribute("aria-expanded", list.hidden ? "false" : "true");
      active = -1;
    });
    input.addEventListener("keydown", function (e) {
      if (list.hidden) return;
      if (e.key === "ArrowDown") { active = Math.min(items.length - 1, active + 1); paint(); e.preventDefault(); }
      else if (e.key === "ArrowUp") { active = Math.max(0, active - 1); paint(); e.preventDefault(); }
      else if (e.key === "Escape") { close(); }
    });
    input.addEventListener("blur", function () { setTimeout(close, 120); });
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var pick = items[active >= 0 ? active : 0] || find(input.value)[0];
      if (pick) choose(pick);
      else {
        input.focus();
        if (out) {
          out.innerHTML = "<p>Type a make and model first, like “Yamaha MT-07” or “SV650”.</p>";
          out.hidden = false;
        }
      }
    });
    root.querySelectorAll("[data-try]").forEach(function (b) {
      b.addEventListener("click", function () {
        var m = (window.MODELS || []).filter(function (x) { return x[0] === b.getAttribute("data-try"); })[0];
        if (m) choose(m);
      });
    });
  };
})();
