/* Inline SVG charts drawn from the data, redrawn at the container's real width
   so labels stay at true pixel size on a 390px phone. Same spec for both charts:
   model in blue, comparison in grey, values printed on the points. */
(function () {
  "use strict";
  var NS = "http://www.w3.org/2000/svg";
  var BLUE = "#1769c2", GREY = "#8a95a2", GREY_INK = "#59636f", GRID = "#dbe2ea", AXIS = "#46536a", INK = "#1a222d";
  var CH = 7.6; // approx width of one Verdana character at 12.5px

  function el(name, attrs, text) {
    var n = document.createElementNS(NS, name);
    for (var k in attrs) n.setAttribute(k, attrs[k]);
    if (text != null) n.textContent = text;
    return n;
  }
  function pct(v) { return v.toFixed(1) + "%"; }

  /* Visual 1: dot-and-line, one row per part */
  function partsChart(host, data) {
    var W = Math.round(host.clientWidth);
    var narrow = W < 560;
    var labelW = narrow ? 0 : 212;
    var x0 = narrow ? 46 : labelW + 8, x1 = W - 44;
    var rowH = narrow ? 62 : 46, top = 6;
    var H = top + data.rows.length * rowH + 30;
    var sx = function (v) { return x0 + (v / data.max) * (x1 - x0); };
    var svg = el("svg", { viewBox: "0 0 " + W + " " + H, width: W, height: H, role: "img", "aria-labelledby": host.getAttribute("data-title-id") });

    for (var t = 0; t <= data.max; t += 2) {
      svg.appendChild(el("line", { x1: sx(t), x2: sx(t), y1: top, y2: H - 26, stroke: GRID, "stroke-width": 1 }));
      svg.appendChild(el("text", { x: sx(t), y: H - 8, "text-anchor": "middle", "font-size": 12, fill: AXIS }, t + "%"));
    }

    data.rows.forEach(function (r, i) {
      var yTop = top + i * rowH;
      var y = narrow ? yTop + 40 : yTop + rowH / 2;
      if (narrow) svg.appendChild(el("text", { x: 0, y: yTop + 17, "font-size": 13, "font-weight": "bold", fill: INK }, r.label));
      else svg.appendChild(el("text", { x: 0, y: y + 4.5, "font-size": 13, "font-weight": "bold", fill: INK }, r.label));

      var a = sx(r.model), b = sx(r.compare);
      svg.appendChild(el("line", { x1: Math.min(a, b), x2: Math.max(a, b), y1: y, y2: y, stroke: "#a9b3be", "stroke-width": 3, "stroke-linecap": "round" }));
      var g = el("circle", { cx: b, cy: y, r: 6.5, fill: GREY, stroke: "#fff", "stroke-width": 1.5 });
      g.appendChild(el("title", {}, data.compareName + ", " + r.label + ": " + pct(r.compare)));
      svg.appendChild(g);
      var m = el("circle", { cx: a, cy: y, r: 7, fill: BLUE, stroke: "#fff", "stroke-width": 1.5 });
      m.appendChild(el("title", {}, data.modelName + ", " + r.label + ": " + pct(r.model)));
      svg.appendChild(m);

      // higher value labelled to the right, lower value to the left (or above when there is no room)
      var hiIsModel = r.model >= r.compare;
      var hiX = hiIsModel ? a : b, loX = hiIsModel ? b : a;
      var hiV = hiIsModel ? r.model : r.compare, loV = hiIsModel ? r.compare : r.model;
      svg.appendChild(el("text", { x: hiX + 12, y: y + 4.5, "font-size": 12.5, "font-weight": "bold", fill: hiIsModel ? BLUE : GREY_INK }, pct(hiV)));
      var loW = pct(loV).length * CH;
      if (loX - 12 - loW >= x0 - 6 && hiX - loX > 2) {
        svg.appendChild(el("text", { x: loX - 12, y: y + 4.5, "text-anchor": "end", "font-size": 12.5, "font-weight": "bold", fill: hiIsModel ? GREY_INK : BLUE }, pct(loV)));
      } else {
        svg.appendChild(el("text", { x: loX, y: y - 12, "text-anchor": "middle", "font-size": 12.5, "font-weight": "bold", fill: hiIsModel ? GREY_INK : BLUE }, pct(loV)));
      }
    });
    return svg;
  }

  /* Visual 2: two lines over miles on the clock */
  function milesChart(host, data) {
    var W = Math.round(host.clientWidth);
    var narrow = W < 560;
    var H = narrow ? 340 : 330;
    var L = narrow ? 34 : 40, R = narrow ? 4 : 10, T = 16, B = narrow ? 84 : 70, FS = narrow ? 11 : 12.5;
    var n = data.bands.length, step = (W - L - R) / n;
    var sx = function (i) { return L + step * (i + 0.5); };
    var sy = function (v) { return T + (1 - v / data.max) * (H - T - B); };
    var svg = el("svg", { viewBox: "0 0 " + W + " " + H, width: W, height: H, role: "img", "aria-labelledby": host.getAttribute("data-title-id") });

    for (var t = 0; t <= data.max; t += 10) {
      svg.appendChild(el("line", { x1: L, x2: W - R, y1: sy(t), y2: sy(t), stroke: t === 0 ? "#9aa6b4" : GRID, "stroke-width": 1 }));
      svg.appendChild(el("text", { x: L - 8, y: sy(t) + 4, "text-anchor": "end", "font-size": 12, fill: AXIS }, t + "%"));
    }
    data.bands.forEach(function (b, i) {
      var lines = narrow && b.label[0].indexOf(" to") > 0 ? [b.label[0].replace(" to", ""), "to", b.label[1]] : b.label;
      lines.forEach(function (line, j) {
        svg.appendChild(el("text", { x: sx(i), y: H - B + 20 + j * 14, "text-anchor": "middle", "font-size": narrow ? 11 : 12, fill: AXIS }, line));
      });
    });
    svg.appendChild(el("text", { x: L + (W - L - R) / 2, y: H - 8, "text-anchor": "middle", "font-size": 12.5, "font-weight": "bold", fill: INK }, data.xLabel));

    function path(key) {
      return data.bands.map(function (b, i) { return (i ? "L" : "M") + sx(i).toFixed(1) + " " + sy(b[key]).toFixed(1); }).join(" ");
    }
    svg.appendChild(el("path", { d: path("compare"), fill: "none", stroke: GREY, "stroke-width": 2.5, "stroke-linejoin": "round" }));
    svg.appendChild(el("path", { d: path("model"), fill: "none", stroke: BLUE, "stroke-width": 3, "stroke-linejoin": "round" }));

    data.bands.forEach(function (b, i) {
      var x = sx(i), up = b.model >= b.compare;
      var gy = sy(b.compare), my = sy(b.model);
      var g = el("circle", { cx: x, cy: gy, r: 4.5, fill: GREY, stroke: "#fff", "stroke-width": 1.5 });
      g.appendChild(el("title", {}, data.compareName + ", " + b.label.join(" ") + " miles: " + pct(b.compare) + " of " + b.compareTests + " tests failed"));
      svg.appendChild(g);
      var m = el("circle", { cx: x, cy: my, r: 5, fill: BLUE, stroke: "#fff", "stroke-width": 1.5 });
      m.appendChild(el("title", {}, data.modelName + ", " + b.label.join(" ") + " miles: " + pct(b.model) + " of " + b.modelTests + " tests failed"));
      svg.appendChild(m);
      svg.appendChild(el("text", { x: x, y: up ? my - 11 : my + 20, "text-anchor": "middle", "font-size": FS, "font-weight": "bold", fill: BLUE, "class": "halo" }, pct(b.model)));
      svg.appendChild(el("text", { x: x, y: up ? gy + 20 : gy - 11, "text-anchor": "middle", "font-size": FS, "font-weight": "bold", fill: GREY_INK, "class": "halo" }, pct(b.compare)));
    });
    return svg;
  }

  var DATA = {
    parts: {
      modelName: "MT-07", compareName: "Other mid-size bikes", max: 10,
      rows: [
        { label: "Lights and electrics", model: 8.8, compare: 7.9 },
        { label: "Reflectors", model: 3.8, compare: 1.9 },
        { label: "Wheels and bearings", model: 2.6, compare: 3.9 },
        { label: "Brakes", model: 2.1, compare: 5.3 },
        { label: "Suspension and steering", model: 1.2, compare: 2.5 }
      ]
    },
    miles: {
      modelName: "MT-07", compareName: "Other mid-size bikes", max: 30, xLabel: "Miles on the clock at the test",
      bands: [
        { label: ["Under", "5,000"], model: 7.6, modelTests: "8,623", compare: 9.5, compareTests: "748,750" },
        { label: ["5,000 to", "10,000"], model: 11.3, modelTests: "9,384", compare: 11.7, compareTests: "1,028,080" },
        { label: ["10,000 to", "20,000"], model: 15.8, modelTests: "10,261", compare: 15.6, compareTests: "1,739,549" },
        { label: ["20,000 to", "40,000"], model: 21.3, modelTests: "5,365", compare: 20.5, compareTests: "1,793,160" },
        { label: ["Over", "40,000"], model: 24.0, modelTests: "825", compare: 22.7, compareTests: "658,711" }
      ]
    }
  };
  var DRAW = { parts: partsChart, miles: milesChart };

  document.querySelectorAll("[data-chart]").forEach(function (host) {
    var kind = host.getAttribute("data-chart"), lastW = 0;
    function draw() {
      var w = Math.round(host.clientWidth);
      if (!w || w === lastW) return;
      lastW = w;
      host.replaceChildren(DRAW[kind](host, DATA[kind]));
    }
    draw();
    if ("ResizeObserver" in window) new ResizeObserver(draw).observe(host);
    else window.addEventListener("resize", draw);
  });
})();
