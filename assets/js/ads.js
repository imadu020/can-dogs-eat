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
  }
};
(function () {
  var cfg = window.ADS_CONFIG || { slots: {} };
  function fill(slot) {
    var code = cfg.slots[slot.getAttribute("data-slot")];
    if (!code) return false;
    var label = document.createElement("div");
    label.className = "ad-label";
    label.textContent = "Advertisement";
    slot.appendChild(label);
    var box = document.createElement("div");
    box.innerHTML = code;
    slot.appendChild(box);
    box.querySelectorAll("script").forEach(function (old) {
      var s = document.createElement("script");
      for (var i = 0; i < old.attributes.length; i++) {
        s.setAttribute(old.attributes[i].name, old.attributes[i].value);
      }
      s.textContent = old.textContent;
      old.replaceWith(s);
    });
    slot.classList.add("filled");
    return true;
  }
  function run() {
    document.querySelectorAll(".ad-slot[data-slot]").forEach(function (slot) {
      if (!fill(slot)) {
        setTimeout(function () { slot.remove(); }, 4500);
      }
    });
  }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", run);
  } else { run(); }
})();
