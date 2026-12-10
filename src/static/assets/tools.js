/* Free calculators on the need pages: Finnish ALV, dish cost, shop inventory.
   Everything runs in the browser; nothing is sent anywhere. */
(function(){
  "use strict";
  var root = document.documentElement, T = window.I18N || {};
  var LOC = { ar: "ar-u-nu-latn", en: "en-IE", fi: "fi-FI" };
  function lang(){ return LOC[root.lang] ? root.lang : "ar"; }
  function tr(k){ var v = T[k]; return v ? (v[lang()] || v.en) : ""; }
  function num(v){
    var s = String(v == null ? "" : v).trim().replace(/\s/g, "").replace(/−/g, "-").replace(",", ".");
    var n = parseFloat(s);
    return isFinite(n) ? n : 0;
  }
  function fmt(n, d){
    if (!isFinite(n)) return "–";
    return new Intl.NumberFormat(LOC[lang()], { minimumFractionDigits: d, maximumFractionDigits: d }).format(n);
  }
  function eur(n){ return fmt(n, 2) + " €"; }
  function $(box, sel){ return box.querySelector(sel); }
  function set(box, key, text){ var el = box.querySelector('[data-out="' + key + '"]'); if (el) el.textContent = text; }

  function vat(box){
    var amount = num($(box, '[name="amount"]').value);
    var rate = num($(box, '[name="rate"]').value) / 100;
    var gross = $(box, '[name="mode"]:checked').value === "gross";
    var net = gross ? amount / (1 + rate) : amount;
    var tax = gross ? amount - net : net * rate;
    set(box, "net", eur(net)); set(box, "vat", eur(tax)); set(box, "gross", eur(net + tax));
  }

  function labels(row){
    row.querySelectorAll("[data-lbl]").forEach(function(sp){ sp.textContent = tr(sp.dataset.lbl); });
    row.querySelector('[name="ing"]').placeholder = tr("tool.ing");
    row.querySelector("[data-del]").setAttribute("aria-label", tr("tool.del"));
  }
  function dishRow(box, name, qty, price, yld){
    var tpl = $(box, "template"), row = tpl.content.firstElementChild.cloneNode(true);
    row.querySelector('[name="ing"]').value = name || "";
    row.querySelector('[name="qty"]').value = qty;
    row.querySelector('[name="price"]').value = price;
    row.querySelector('[name="yield"]').value = yld;
    labels(row);
    $(box, "[data-rows]").appendChild(row);
    return row;
  }
  function dish(box){
    var cost = 0;
    box.querySelectorAll("[data-row]").forEach(function(r){
      var y = num(r.querySelector('[name="yield"]').value) / 100;
      var c = y > 0 ? num(r.querySelector('[name="qty"]').value) * num(r.querySelector('[name="price"]').value) / y : 0;
      r.querySelector('[data-out="line"]').textContent = eur(c);
      cost += c;
    });
    var target = num($(box, '[name="target"]').value) / 100;
    var pnet = target > 0 ? cost / target : NaN;
    set(box, "cost", eur(cost)); set(box, "pnet", eur(pnet)); set(box, "pgross", eur(pnet * 1.135));
  }

  function stock(box){
    var onhand = num($(box, '[name="onhand"]').value), daily = num($(box, '[name="daily"]').value);
    var lead = num($(box, '[name="lead"]').value), safety = num($(box, '[name="safety"]').value);
    var ss = daily * safety, rop = daily * lead + ss;
    set(box, "days", daily > 0 ? fmt(onhand / daily, 1) : "–");
    set(box, "ss", fmt(ss, 1)); set(box, "rop", fmt(rop, 1));
    var st = $(box, "[data-out=status]"), now = daily > 0 && onhand <= rop;
    st.textContent = daily > 0 ? tr(now ? "tool.now" : "tool.ok") : "";
    st.classList.toggle("is-now", now);
  }

  var RUN = { vat: vat, dish: dish, stock: stock };
  var boxes = document.querySelectorAll("[data-tool]");
  boxes.forEach(function(box){
    var run = RUN[box.dataset.tool];
    if (!run) return;
    if (box.dataset.tool === "dish") {
      [["", "0,12", "9,50", "100"], ["", "0,25", "1,20", "100"], ["", "0,08", "6,00", "90"]].forEach(function(r){ dishRow(box, r[0], r[1], r[2], r[3]); });
      $(box, "[data-add]").addEventListener("click", function(){ var r = dishRow(box, "", "", "", "100"); r.querySelector('[name="ing"]').focus(); run(box); });
      box.addEventListener("click", function(ev){
        var b = ev.target.closest("[data-del]");
        if (b && box.querySelectorAll("[data-row]").length > 1) { b.closest("[data-row]").remove(); run(box); }
      });
    }
    box.addEventListener("input", function(){ run(box); });
    box.addEventListener("change", function(){ run(box); });
    run(box);
  });
  // re-format numbers and texts when the visitor switches language
  new MutationObserver(function(){
    T = window.I18N || T;
    boxes.forEach(function(box){
      box.querySelectorAll("[data-row]").forEach(labels);
      var run = RUN[box.dataset.tool]; if (run) run(box);
    });
  }).observe(root, { attributes: true, attributeFilter: ["lang"] });
})();
