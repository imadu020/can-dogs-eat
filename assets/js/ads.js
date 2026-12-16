/* CanDogsEat — ad loader. Adsterra NOT yet wired (registration is in the launch
   chain owed — see CHAIN_OWED.md). Standard fleet structure: page-top = 728x90
   banner, page-bottom = 300x250 + Native, plus in-flow slots after the food-page
   verdict/why section (food-after-why), below the checker tool (checker-after)
   and below the toxic-foods table (toxic-after-table) — all in-flow, labelled
   when filled, never inside or over the emergency banner. NO popunder, NO social bar.
   Empty slots remove themselves — nothing shows until real keys are pasted. */
window.ADS_CONFIG = {
  slots: {
    "page-top": "",
    "page-bottom": "",
    "food-after-why": "",
    "checker-after": "",
    "toxic-after-table": ""
  },
  smartlink: ""
};

/* Loader (16 Dec 2026 ads audit fix, fleet pattern from image-tools):
   - Slots load ONE AT A TIME. Banner units share the global
     `atOptions`; injecting both at once let the second unit's config
     overwrite the first before its script ran, so at most one banner
     could show. Sequential loading keeps each config with its script.
   - The label appears only when an ad actually fills.
   - A slot whose ad never fills removes itself after 20s (was 4.5s,
     which deleted slow-filling ads on mobile connections).
   - A slot hidden by CSS at this width (728px leader on phones) is
     not loaded at all — no invisible impressions.
   - Empty config (keys not yet captured): every slot removes itself
     at once, nothing shows, no blank box. Paste this site's own
     Adsterra codes into ADS_CONFIG above when they exist. */
(function () {
  var cfg = window.ADS_CONFIG || { slots: {} };
  function run() {
    if (cfg.smartlink) {
      var foot = document.querySelector(".site-foot-in, footer .foot-in, footer");
      if (foot && !foot.querySelector(".ad-sponsored")) {
        var p = document.createElement("p");
        p.className = "small ad-sponsored";
        var a = document.createElement("a");
        a.href = cfg.smartlink;
        a.rel = "sponsored noopener";
        a.textContent = "Sponsored";
        p.appendChild(a);
        foot.appendChild(p);
      }
    }
    var queue = Array.prototype.slice.call(
      document.querySelectorAll(".ad-slot[data-slot]"));
    function filled(el) {
      var ok = false;
      el.querySelectorAll("iframe").forEach(function (f) {
        if (f.offsetHeight > 0) ok = true;
      });
      if (!ok) {
        el.querySelectorAll("[id^='container-']").forEach(function (c) {
          if (c.childElementCount > 0 && c.offsetHeight > 0) ok = true;
        });
      }
      return ok;
    }
    function watch(el, label) {
      var tries = 0;
      var t = setInterval(function () {
        tries++;
        if (filled(el)) {
          el.classList.add("filled");
          label.style.display = "";
          clearInterval(t);
        } else if (tries >= 40) { /* 20s */
          clearInterval(t);
          el.remove();
        }
      }, 500);
    }
    function loadNext() {
      var el = queue.shift();
      if (!el) return;
      var code = cfg.slots[el.getAttribute("data-slot")];
      if (!code) { el.remove(); loadNext(); return; }
      if (getComputedStyle(el).display === "none") { loadNext(); return; }
      var label = document.createElement("div");
      label.className = "ad-label";
      label.textContent = "Advertisement";
      label.style.display = "none";
      var body = document.createElement("div");
      body.className = "ad-body";
      body.innerHTML = code;
      el.appendChild(label);
      el.appendChild(body);
      watch(el, label);
      var scripts = Array.prototype.slice.call(body.querySelectorAll("script"));
      (function runScript() {
        var old = scripts.shift();
        if (!old) { loadNext(); return; }
        var s = document.createElement("script");
        for (var i = 0; i < old.attributes.length; i++) {
          s.setAttribute(old.attributes[i].name, old.attributes[i].value);
        }
        if (old.textContent) s.textContent = old.textContent;
        var advanced = false;
        function advance() { if (!advanced) { advanced = true; runScript(); } }
        if (s.src) {
          s.onload = advance;
          s.onerror = advance;
          setTimeout(advance, 4000); /* never stall the queue */
        }
        old.replaceWith(s);
        if (!s.src) advance();
      })();
    }
    loadNext();
  }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", run);
  } else { run(); }
})();
