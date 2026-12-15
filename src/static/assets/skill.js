/* skill.html: show the live Skill version from the update file, so the page never needs editing after a release. */
(function () {
  "use strict";
  var el = document.querySelector(".sk-v[data-src]");
  if (!el || !window.fetch) return;
  fetch(el.getAttribute("data-src"), { cache: "no-store" })
    .then(function (r) { return r.ok ? r.text() : ""; })
    .then(function (t) {
      var m = /^version=(\d+\.\d+\.\d+)\s*$/m.exec(t || "");
      if (m) el.textContent = m[1];
    })
    .catch(function () {});
})();
