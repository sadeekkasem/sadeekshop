(function(){
  "use strict";
  var f = document.getElementById("reqForm");
  if (!f) return;
  var T = window.I18N || {}, root = document.documentElement, EMAIL = f.dataset.email;
  function L(k, l){ var v = T[k]; return v ? v[l || root.lang] || v.en : ""; }
  function val(n){ return (f.elements[n].value || "").trim(); }
  var EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
  function check(){
    var ok = true, first = null;
    [["name", function(v){ return v.length > 0; }],
     ["email", function(v){ return EMAIL_RE.test(v); }],
     ["desc", function(v){ return v.length > 0; }]].forEach(function(r){
      var el = f.elements[r[0]], good = r[1](val(r[0])), msg = document.getElementById(el.id + "-err");
      el.setAttribute("aria-invalid", good ? "false" : "true");
      if (msg) msg.hidden = good;
      if (!good) { ok = false; if (!first) first = el; }
    });
    if (first) first.focus();
    return ok;
  }
  // Builds the mailto: link. Subject always uses the English type name; body labels follow the page language.
  function buildMailto(){
    var l = root.lang, type = val("type"), typeEn = L("req.t." + type, "en"), typeL = L("req.t." + type, l);
    var opt = L("req.f.opt", l).replace(/[()]/g, "");
    var lines = [
      L("req.f.name", l) + ": " + val("name"),
      L("req.f.email", l) + ": " + val("email"),
      L("req.f.type", l) + ": " + typeL + (l !== "en" ? " (" + typeEn + ")" : ""),
      L("req.f.deadline", l) + ": " + (val("deadline") || "-"),
      L("req.f.budget", l) + ": " + (val("budget") || "-"),
      "",
      L("req.f.desc", l) + ":",
      val("desc")
    ];
    var subject = f.dataset.subject || ("Custom template request - " + typeEn);
    var body = lines.join("\r\n").replace(/\r?\n/g, "\r\n");
    return "mailto:" + EMAIL + "?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(body);
  }
  window.buildRequestMailto = buildMailto;
  // Copy buttons: for phones where no email app opens (webmail only). Text = address, subject and the same body as the email.
  function copy(text) {
    var ok = document.getElementById("reqCopyOk");
    function done() { if (ok) { ok.hidden = false; setTimeout(function(){ ok.hidden = true; }, 2500); } }
    if (navigator.clipboard && window.isSecureContext) { navigator.clipboard.writeText(text).then(done, function(){ legacy(text); done(); }); }
    else { legacy(text); done(); }
  }
  function legacy(text) {
    var ta = document.createElement("textarea"); ta.value = text; ta.setAttribute("readonly", ""); ta.style.position = "fixed"; ta.style.opacity = "0";
    document.body.appendChild(ta); ta.select(); try { document.execCommand("copy"); } catch (x) {} document.body.removeChild(ta);
  }
  f.addEventListener("click", function(ev){
    var b = ev.target.closest && ev.target.closest("[data-copy]");
    if (!b) return;
    ev.preventDefault();
    if (b.getAttribute("data-copy") === "email") { copy(EMAIL); return; }
    if (!check()) return;
    var m = buildMailto(), q = m.split("?")[1] || "", sp = new URLSearchParams(q);
    copy(EMAIL + "\n" + (sp.get("subject") || "") + "\n\n" + (sp.get("body") || "").replace(/\r\n/g, "\n"));
  });
  try {
    var qt = new URLSearchParams(location.search).get("type"), sel = f.elements.type;
    if (qt && sel && sel.options) { for (var i = 0; i < sel.options.length; i++) { if (sel.options[i].value === qt) { sel.value = qt; break; } } }
  } catch (x) {}
  f.addEventListener("input", function(ev){
    var el = ev.target, msg = document.getElementById(el.id + "-err");
    if (el.getAttribute("aria-invalid") === "true" && msg) { el.setAttribute("aria-invalid","false"); msg.hidden = true; }
  });
  f.addEventListener("submit", function(ev){
    ev.preventDefault();
    document.getElementById("reqOk").hidden = true;
    if (!check()) return;
    // data-channel="email" on the form: the order goes by email only (the owner's choice), never WhatsApp.
    var wa = f.dataset.channel === "email" ? "" : ((window.SITE && window.SITE.wa) || "");
    if (wa) {
      var l = root.lang, typeL = L("req.t." + val("type"), l);
      var text = [L("req.msg.hi", l), "",
        L("req.f.name", l) + ": " + val("name"),
        L("req.f.email", l) + ": " + val("email"),
        L("req.f.type", l) + ": " + typeL,
        L("req.f.deadline", l) + ": " + (val("deadline") || "-"),
        L("req.f.budget", l) + ": " + (val("budget") || "-"), "",
        L("req.f.desc", l) + ":", val("desc")].join("\n");
      var url = "https://wa.me/" + wa + "?text=" + encodeURIComponent(text);
      f.dataset.lastHref = url;
      window.open(url, "_blank", "noopener");
    } else {
      var href = buildMailto();
      f.dataset.lastHref = href;
      window.location.href = href;
    }
    document.getElementById("reqOk").hidden = false;
  });
})();
