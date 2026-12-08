/* Product video popup: the "شاهد الفيديو" button on a product card opens a vertical player in a <dialog>.
   The video is only loaded when the dialog opens (preload="none") and never starts by itself. */
(function () {
  "use strict";
  var dlg = document.getElementById("pvDlg");
  if (!dlg) return;
  var items = Array.prototype.slice.call(dlg.querySelectorAll(".pv-item"));
  var current = null, opener = null;
  function show(pid, btn) {
    var found = null;
    items.forEach(function (it) {
      var on = it.getAttribute("data-pv-pid") === pid;
      it.hidden = !on;
      if (on) found = it;
    });
    if (!found) return;
    current = found.querySelector("video");
    opener = btn || null;
    if (typeof dlg.showModal === "function") dlg.showModal(); else dlg.setAttribute("open", "");
    document.documentElement.classList.add("pv-lock");
    try { current.load(); } catch (e) {}
  }
  function stop() {
    items.forEach(function (it) { var v = it.querySelector("video"); if (v && !v.paused) v.pause(); });
    document.documentElement.classList.remove("pv-lock");
    if (opener && opener.focus) { try { opener.focus({ preventScroll: true }); } catch (e) { opener.focus(); } }
  }
  document.addEventListener("click", function (ev) {
    var b = ev.target.closest && ev.target.closest("[data-pv-open]");
    if (b) { ev.preventDefault(); show(b.getAttribute("data-pv-open"), b); return; }
    if (ev.target.closest && ev.target.closest("[data-pv-close]")) { dlg.close(); return; }
    if (ev.target === dlg) {  // click on the dark backdrop
      var r = dlg.querySelector(".pv-box").getBoundingClientRect();
      if (ev.clientX < r.left || ev.clientX > r.right || ev.clientY < r.top || ev.clientY > r.bottom) dlg.close();
    }
  });
  dlg.addEventListener("close", stop);
  dlg.addEventListener("cancel", function () { /* Esc: the browser closes the dialog, then "close" fires */ });
})();
