/* CanDogsEat — Beyond-Winners features (7 Dec 2026):
   1. Shareable verdict cards — canvas image rendered from the food's own
      published data (name, verdict, why) and downloaded as a PNG.
   2. Household danger sweep — checklist over the toxic foods only, ticks in
      localStorage (this device only), ending in a printable fridge card.
   3. Treat planner — 7-day rotation from SAFE foods only, portions quoted
      verbatim from each food's published per-size guidance.
   Everything below reads /assets/data/foods.json — the same data the food
   pages are built from. No verdict, fact or portion is generated here. */
(function () {
  if (window.__cdeFeatures) return;
  window.__cdeFeatures = true;

  /* LABEL feeds the canvas share-card only (a generated content image, drawn
     text). The page's own visual layer uses SVG discs — see DISC_T below. */
  var LABEL = { s: ["✅", "SAFE", "Safe for dogs in the stated portions"], m: ["⚠️", "CAUTION", "Caution — small amounts only, or avoid"], t: ["❌", "TOXIC", "Toxic — never feed"] };
  var DISC_T = '<span class="v-ico v-t"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg></span>';
  var VCOLOR = { s: "#1B7A43", m: "#B26A00", t: "#B3261E" }; /* the site's own verdict colours (style.css .big-verdict) */
  var BRAND = "#00E676"; /* site colour — untouched */
  var SITE = "CanDogsEat";
  var SWEEP_KEY = "cde-danger-sweep";
  var PLAN_KEY = "cde-treat-plan";
  var DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];
  var FOODS = null;

  function esc(s) {
    return String(s == null ? "" : s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  }
  function store(key) {
    try { return JSON.parse(localStorage.getItem(key) || "null"); } catch (e) { return null; }
  }
  function save(key, val) {
    try { localStorage.setItem(key, JSON.stringify(val)); } catch (e) { /* private mode — feature still works for the visit */ }
  }
  function bySlug(slug) {
    return (FOODS || []).filter(function (f) { return f.s === slug; })[0] || null;
  }

  /* ---------------- 1. verdict cards ---------------- */
  function wrapLines(ctx, text, maxWidth, maxLines) {
    var words = String(text).split(/\s+/), lines = [], cur = "";
    for (var i = 0; i < words.length; i++) {
      var t = cur ? cur + " " + words[i] : words[i];
      if (ctx.measureText(t).width > maxWidth && cur) { lines.push(cur); cur = words[i]; }
      else cur = t;
      if (lines.length === maxLines) break;
    }
    if (cur && lines.length < maxLines) lines.push(cur);
    var full = lines.join(" ");
    if (full.length < String(text).length) lines[lines.length - 1] += "…";
    return lines;
  }

  /* Draws the card for food f onto ctx of a W×H canvas. Pure drawing from
     f's own fields — exported for tests. */
  function drawCard(ctx, f, W, H) {
    var v = LABEL[f.v];
    ctx.fillStyle = "#ffffff"; ctx.fillRect(0, 0, W, H);
    ctx.fillStyle = BRAND; ctx.fillRect(0, 0, W, 28); ctx.fillRect(0, H - 28, W, 28);
    ctx.fillStyle = VCOLOR[f.v]; ctx.fillRect(0, 28, 14, H - 56);
    ctx.textBaseline = "alphabetic";
    ctx.fillStyle = "#0b4d21"; ctx.font = "900 44px system-ui, sans-serif";
    ctx.fillText("🐾 " + SITE, 56, 92);
    ctx.fillStyle = "#33475c"; ctx.font = "600 26px system-ui, sans-serif";
    ctx.fillText("can-dogs-eat.pages.dev", 58, 132);
    ctx.fillStyle = "#12212e"; ctx.font = "800 54px system-ui, sans-serif";
    var q = wrapLines(ctx, "Can dogs eat " + f.n.toLowerCase() + "?", W - 140, 2);
    q.forEach(function (ln, i) { ctx.fillText(ln, 56, 208 + i * 62); });
    var vy = 208 + q.length * 62 + 26;
    ctx.fillStyle = VCOLOR[f.v]; ctx.font = "900 64px system-ui, sans-serif";
    ctx.fillText(v[0] + " " + v[1], 56, vy);
    ctx.fillStyle = "#33475c"; ctx.font = "700 34px system-ui, sans-serif";
    ctx.fillText(f.n + " — " + v[2], 58, vy + 52);
    ctx.fillStyle = "#12212e"; ctx.font = "400 32px system-ui, sans-serif";
    var why = wrapLines(ctx, f.why, W - 140, 3);
    why.forEach(function (ln, i) { ctx.fillText(ln, 56, vy + 118 + i * 44); });
    ctx.fillStyle = "#5a6b7a"; ctx.font = "600 24px system-ui, sans-serif";
    ctx.fillText("Full answer, portions & what to do if already eaten: " + SITE, 56, H - 56);
    return { verdictText: v[0] + " " + v[1], shortText: f.n + " — " + v[2], whyLines: why, questionLines: q };
  }

  function shareCard(f) {
    if (!f) return;
    var c = document.createElement("canvas");
    c.width = 1200; c.height = 630;
    drawCard(c.getContext("2d"), f, c.width, c.height);
    var done = function (blob) {
      if (!blob) return;
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "candogseat-" + f.s + "-verdict.png";
      document.body.appendChild(a); a.click();
      setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 400);
    };
    if (c.toBlob) c.toBlob(done, "image/png");
    else { /* very old browsers: data-URL fallback */
      var a = document.createElement("a");
      a.href = c.toDataURL("image/png");
      a.download = "candogseat-" + f.s + "-verdict.png";
      document.body.appendChild(a); a.click(); a.remove();
    }
  }
  window.CDECard = shareCard;

  function wireFoodCardButton() {
    var btn = document.querySelector("[data-card-slug]");
    if (!btn) return;
    btn.addEventListener("click", function () { shareCard(bySlug(btn.getAttribute("data-card-slug"))); });
  }

  /* ---------------- 2. household danger sweep ---------------- */
  function wireSweep() {
    var list = document.getElementById("sweep-list");
    if (!list) return;
    var ticks = store(SWEEP_KEY) || {};
    var boxes = list.querySelectorAll(".sweep-tick");
    var fridgeList = document.getElementById("fridge-list");
    var fridgeEmpty = document.getElementById("fridge-empty");
    var progress = document.getElementById("sweep-progress");

    function render() {
      var ticked = [];
      boxes.forEach(function (b) { if (ticks[b.getAttribute("data-slug")]) ticked.push(b.getAttribute("data-slug")); });
      if (progress) progress.textContent = "Checked " + Object.keys(ticks).filter(function (k) { return ticks[k]; }).length + " of " + boxes.length + " toxic foods · " + ticked.length + " found in your home";
      fridgeList.innerHTML = ticked.map(function (slug) {
        var f = bySlug(slug);
        return f ? "<li><strong>" + DISC_T + " " + esc(f.n) + "</strong> — " + esc(f.act) + "</li>" : "";
      }).join("");
      if (fridgeEmpty) fridgeEmpty.style.display = ticked.length ? "none" : "";
    }
    boxes.forEach(function (b) {
      var slug = b.getAttribute("data-slug");
      b.checked = !!ticks[slug];
      b.addEventListener("change", function () {
        if (b.checked) ticks[slug] = 1; else delete ticks[slug];
        save(SWEEP_KEY, ticks);
        render();
      });
    });
    var printBtn = document.getElementById("fridge-print");
    if (printBtn) printBtn.addEventListener("click", function () { window.print(); });
    render();
  }

  /* ---------------- 3. treat planner ---------------- */
  /* SAFE foods only, and only those whose published guidance carries a
     portion for this size (never "skip"). Toxic/caution never appear. */
  function plannerPool(foods, size) {
    return foods.filter(function (f) {
      return f.v === "s" && f.por && f.por[size] && f.por[size] !== "skip";
    }).sort(function (a, b) { return a.n.localeCompare(b.n); });
  }
  /* 7-day rotation cycling the visitor's own picks; every portion is the
     food's published por[size] string, verbatim. */
  function buildRotation(foods, slugs, size) {
    var picked = slugs.map(function (s) {
      return foods.filter(function (f) { return f.s === s && f.v === "s" && f.por && f.por[size] && f.por[size] !== "skip"; })[0];
    }).filter(Boolean);
    if (!picked.length) return [];
    return DAYS.map(function (d, i) {
      var f = picked[i % picked.length];
      return { day: d, slug: f.s, name: f.n, portion: f.por[size] };
    });
  }

  function wirePlanner() {
    var box = document.getElementById("planner-foods");
    if (!box) return;
    var sizeSel = document.getElementById("planner-size");
    var planBox = document.getElementById("planner-plan");
    var note = document.getElementById("planner-note");
    var chosen = {};

    function renderPlan(plan) {
      if (!plan || !plan.days || !plan.days.length) { planBox.innerHTML = ""; return; }
      planBox.innerHTML = "<h3>Your 7-day treat rotation (" + esc(plan.size) + " dog)</h3>" +
        "<table class=\"data\"><tr><th>Day</th><th>Treat</th><th>Portion — as published for a " + esc(plan.size) + " dog</th></tr>" +
        plan.days.map(function (d) {
          return "<tr><td>" + esc(d.day) + "</td><td><a href=\"/foods/" + esc(d.slug) + "/\">" + esc(d.name) + "</a></td><td>" + esc(d.portion) + "</td></tr>";
        }).join("") + "</table>" +
        "<p class=\"small\">Saved on this device only — nothing is uploaded. Portions are quoted word-for-word from each food's page; keep all treats under about 10% of your dog's daily calories.</p>";
    }
    function renderPool() {
      var size = sizeSel.value;
      var pool = plannerPool(FOODS, size);
      var safeTotal = FOODS.filter(function (f) { return f.v === "s"; }).length;
      if (note) note.textContent = "Showing " + pool.length + " of " + safeTotal + " safe foods — only safe foods with a published " + size + "-dog portion are listed. Safe foods whose guidance gives no per-size portion are left out rather than guessed, exactly as the portion calculator handles them. Toxic and caution foods never appear here.";
      box.innerHTML = pool.map(function (f) {
        return "<label class=\"planner-pick\"><input type=\"checkbox\" value=\"" + esc(f.s) + "\"" + (chosen[f.s] ? " checked" : "") + "> " + esc(f.n) + " <span class=\"small\">(" + esc(f.por[size]) + ")</span></label>";
      }).join("");
      box.querySelectorAll("input[type=checkbox]").forEach(function (cb) {
        cb.addEventListener("change", function () {
          if (cb.checked) chosen[cb.value] = 1; else delete chosen[cb.value];
        });
      });
    }
    sizeSel.addEventListener("change", renderPool);
    document.getElementById("planner-build").addEventListener("click", function () {
      var size = sizeSel.value;
      var days = buildRotation(FOODS, Object.keys(chosen), size);
      if (!days.length) {
        planBox.innerHTML = "<p class=\"sr-none\">Tick at least one safe food above first — then build the week.</p>";
        return;
      }
      var plan = { size: size, days: days };
      save(PLAN_KEY, plan);
      renderPlan(plan);
      planBox.scrollIntoView({ block: "nearest", behavior: "smooth" });
    });
    var clearBtn = document.getElementById("planner-clear");
    if (clearBtn) clearBtn.addEventListener("click", function () {
      try { localStorage.removeItem(PLAN_KEY); } catch (e) {}
      chosen = {}; renderPool(); planBox.innerHTML = "";
    });
    renderPool();
    renderPlan(store(PLAN_KEY));
  }

  window.CDEFeatures = { drawCard: drawCard, plannerPool: plannerPool, buildRotation: buildRotation, LABEL: LABEL };

  fetch("/assets/data/foods.json")
    .then(function (r) { return r.json(); })
    .then(function (data) { FOODS = data; wireFoodCardButton(); wireSweep(); wirePlanner(); })
    .catch(function () { /* features simply stay inert if data fails */ });
})();
