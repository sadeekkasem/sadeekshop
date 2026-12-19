/* Phone bar at the bottom of a product page / the landing-page service page.
   Shows the page's main button only while none of the elements in data-watch (the main buttons, the form, the footer)
   is on screen, so the same button is never shown twice. Phones only (CSS hides it on wider screens). */
(function () {
  "use strict";
  var bar = document.getElementById("mSticky");
  if (!bar || !("IntersectionObserver" in window)) return;
  var root = document.documentElement, seen = new Set(), started = false;
  var watch = Array.prototype.slice.call(document.querySelectorAll(bar.getAttribute("data-watch") || "")).filter(function (n) { return n !== bar && !bar.contains(n); });
  function update() {
    var show = started && seen.size === 0 && !document.querySelector("dialog[open]");
    bar.hidden = !show;
    root.classList.toggle("has-sticky", show);
  }
  var io = new IntersectionObserver(function (list) {
    list.forEach(function (en) { if (en.isIntersecting) seen.add(en.target); else seen.delete(en.target); });
    update();
  });
  watch.forEach(function (n) { io.observe(n); });
  // Not on first paint: only after the visitor has scrolled a little.
  window.addEventListener("scroll", function once() { started = true; update(); window.removeEventListener("scroll", once); }, { passive: true });
  document.addEventListener("close", update, true);
  document.addEventListener("click", function () { setTimeout(update, 0); });
})();
