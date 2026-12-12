/* Free-download offer (until 10 Jan 2027) and reviews.
   - Card/product-page button opens a popup; the visitor types an email; the "free-offer" function (Supabase) saves it and returns a 2-minute download link.
   - After the end time every [data-offer] element is removed, so the offer ends by itself even on a cached page (the function also refuses).
   - Approved reviews are read from the public "reviews" table and shown on product pages; new reviews are saved as "pending" and appear only after the owner approves them.
   Everything typed by visitors is shown with textContent, never as HTML. */
(function () {
  "use strict";
  var C = window.FREE_OFFER || {}, T = window.I18N || {}, root = document.documentElement;
  var endMs = Date.parse(C.end || "");
  var open = C.on === true && Date.now() < endMs;   // a missing or broken date means closed
  function tr(k) { var v = T[k]; return v ? (v[root.lang] || v.en || "") : ""; }
  function $(id) { return document.getElementById(id); }
  var EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

  if (!open) {
    Array.prototype.forEach.call(document.querySelectorAll("[data-offer]"), function (n) { n.parentNode && n.parentNode.removeChild(n); });
  }
  // Buy buttons are held back (hidden, no link) while the offer runs. After the end date give them back, even on a cached page.
  // Only when the page itself says the offer is over for a correct date; a broken date keeps them held (the offer is not over by guess).
  if (isFinite(endMs) && Date.now() >= endMs) {
    Array.prototype.forEach.call(document.querySelectorAll("[data-hold]"), function (n) {
      var h = n.getAttribute("data-hold-href");
      if (h) { n.setAttribute("href", h); n.removeAttribute("data-hold-href"); n.removeAttribute("aria-disabled"); n.removeAttribute("tabindex"); }
      n.removeAttribute("data-hold");
    });
  }

  // ---------- download popup ----------
  var dlg = $("foDlg"), form = $("foForm");
  if (open && dlg && form) {
    var cur = "", busy = false;
    var ask = $("foAsk"), ok = $("foOk"), msg = $("foMsg"), nameEl = $("foName"), go = $("foGo");
    var say = function (k) { msg.hidden = !k; msg.textContent = k ? tr(k) : ""; msg.setAttribute("data-k", k || ""); };
    var openFor = function (pid) {
      cur = pid; busy = false; form.reset(); ask.hidden = false; ok.hidden = true; say("");
      nameEl.setAttribute("data-i18n", "p." + pid + ".name"); nameEl.textContent = tr("p." + pid + ".name");
      $("foRev").setAttribute("href", "product-" + pid + ".html#reviews");
      go.disabled = false;
      if (typeof dlg.showModal === "function") dlg.showModal(); else dlg.setAttribute("open", "");
      root.classList.add("fo-lock");
      setTimeout(function () { try { $("foEmail").focus(); } catch (e) {} }, 50);
    };
    document.addEventListener("click", function (ev) {
      var b = ev.target.closest && ev.target.closest("[data-free-open]");
      if (b) { ev.preventDefault(); if (Date.now() < endMs) openFor(b.getAttribute("data-free-open")); return; }
      if (ev.target.closest && ev.target.closest("[data-fo-close]")) { dlg.close(); return; }
      if (ev.target === dlg) { var r = form.getBoundingClientRect(); if (ev.clientX < r.left || ev.clientX > r.right || ev.clientY < r.top || ev.clientY > r.bottom) dlg.close(); }
    });
    dlg.addEventListener("close", function () { root.classList.remove("fo-lock"); });
    document.addEventListener("langchange", function () { var k = msg.getAttribute("data-k"); if (k) msg.textContent = tr(k); });
    form.addEventListener("submit", function (ev) {
      ev.preventDefault();
      if (busy) return;
      var email = form.elements.email.value.trim();
      if (!EMAIL_RE.test(email)) { say("offer.err.email"); form.elements.email.focus(); return; }
      if (!$("foConsent").checked) { say("offer.err.consent"); return; }
      busy = true; go.disabled = true; say("");
      fetch(C.api, { method: "POST", headers: { "content-type": "application/json", "apikey": C.key },
        body: JSON.stringify({ email: email, slug: cur, lang: root.lang, website: form.elements.website.value }) })
        .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { return { s: r.status, j: j }; }); })
        .then(function (x) {
          if (x.s === 200 && x.j.url) {
            $("foLink").setAttribute("href", x.j.url); ask.hidden = true; ok.hidden = false;
            try { window.location.assign(x.j.url); } catch (e) {}
            return;
          }
          say(x.s === 410 ? "offer.err.closed" : x.s === 404 ? "offer.err.nofile" : x.s === 429 ? "offer.err.busy" : x.s === 400 ? "offer.err.email" : "offer.err.net");
          busy = false; go.disabled = false;
        })
        .catch(function () { say("offer.err.net"); busy = false; go.disabled = false; });
    });
  }

  // ---------- reviews (product pages) ----------
  var sec = $("reviews"), list = $("rvList");
  if (sec && list && C.pid) {
    var REST = C.sb + "/rest/v1/reviews", H = { "apikey": C.key, "authorization": "Bearer " + C.key };
    var fmtDate = function (iso) { try { return new Date(iso).toLocaleDateString(root.lang === "ar" ? "ar" : root.lang === "fi" ? "fi-FI" : "en-GB"); } catch (e) { return ""; } };
    var stars = function (n) {
      var s = document.createElement("span"); s.className = "rv-stars-ro"; s.setAttribute("role", "img"); s.setAttribute("aria-label", n + "/5 " + tr("rev.stars"));
      for (var i = 1; i <= 5; i++) { var x = document.createElement("span"); x.textContent = "\u2605"; if (i > n) x.className = "off"; s.appendChild(x); }
      return s;
    };
    var render = function (rows) {
      list.textContent = "";
      rows.forEach(function (r) {
        var li = document.createElement("li"); li.className = "rv-item";
        var top = document.createElement("div"); top.className = "rv-top";
        var who = document.createElement("span"); who.className = "rv-who"; who.textContent = r.author;
        var date = document.createElement("span"); date.className = "rv-date"; date.textContent = fmtDate(r.created_at);
        top.appendChild(who); top.appendChild(stars(r.rating)); top.appendChild(date);
        var p = document.createElement("p"); p.className = "rv-text"; p.textContent = r.body;
        li.appendChild(top); li.appendChild(p); list.appendChild(li);
      });
      $("rvHead").hidden = rows.length === 0;
      sec.hidden = rows.length === 0 && !$("rvForm");
    };
    fetch(REST + "?product_slug=eq." + encodeURIComponent(C.pid) + "&status=eq.approved&select=author,rating,body,created_at&order=created_at.desc&limit=30", { headers: H })
      .then(function (r) { return r.ok ? r.json() : []; }).then(function (rows) { if (Array.isArray(rows)) render(rows); }).catch(function () {});

    var rf = $("rvForm");
    if (open && rf) {
      var rmsg = $("rvMsg"), rgo = $("rvGo"), rate = 0, sending = false;
      var rsay = function (k, good) { rmsg.hidden = !k; rmsg.textContent = k ? tr(k) : ""; rmsg.className = "fo-msg" + (good ? " ok" : ""); rmsg.setAttribute("data-k", k || ""); };
      var labels = rf.querySelectorAll(".rv-stars label");
      var paint = function (n) { Array.prototype.forEach.call(labels, function (l, i) { l.classList.toggle("on", i < n); }); };
      Array.prototype.forEach.call(labels, function (l, i) {
        l.addEventListener("mouseenter", function () { paint(i + 1); });
        l.querySelector("input").addEventListener("change", function () { rate = i + 1; paint(rate); });
      });
      $("rvStars").addEventListener("mouseleave", function () { paint(rate); });
      document.addEventListener("langchange", function () { var k = rmsg.getAttribute("data-k"); if (k) rmsg.textContent = tr(k); });
      rf.addEventListener("submit", function (ev) {
        ev.preventDefault();
        if (sending || Date.now() >= endMs) return;
        var author = rf.elements.author.value.trim(), body = rf.elements.body.value.trim();
        if (!author || author.length > 60 || body.length < 5 || body.length > 1000 || rate < 1) { rsay("rev.err.input"); return; }
        if (rf.elements.website.value) return;   // hidden field: only robots fill it
        sending = true; rgo.disabled = true; rsay("");
        fetch(REST, { method: "POST", headers: { "apikey": C.key, "authorization": "Bearer " + C.key, "content-type": "application/json", "prefer": "return=minimal" },
          body: JSON.stringify({ product_slug: C.pid, author: author, rating: rate, body: body, lang: root.lang }) })
          .then(function (r) {
            if (r.status === 201) { rf.reset(); rate = 0; paint(0); rsay("rev.thanks", true); }
            else { rsay("rev.err.net"); }
            sending = false; rgo.disabled = false;
          })
          .catch(function () { rsay("rev.err.net"); sending = false; rgo.disabled = false; });
      });
    }
  }
})();
