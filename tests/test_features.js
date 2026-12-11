/* Node tests for assets/js/features.js — runs the real card renderer and
   planner logic against the real assets/data/foods.json.
   Run via tests/run_tests.py (or: node tests/test_features.js). */
"use strict";
const fs = require("fs");
const path = require("path");
const ROOT = path.join(__dirname, "..");
const FOODS = JSON.parse(fs.readFileSync(path.join(ROOT, "assets/data/foods.json"), "utf8"));

let passed = 0, failed = 0;
function ok(cond, name) { if (cond) { passed++; } else { failed++; console.log("FAIL: " + name); } }

/* --- minimal browser stubs so features.js loads outside a browser --- */
const store = {};
global.localStorage = { getItem: k => (k in store ? store[k] : null), setItem: (k, v) => { store[k] = String(v); }, removeItem: k => { delete store[k]; } };
global.window = global;
global.document = {
  querySelector: () => null,
  getElementById: () => null,
  createElement: () => ({ getContext: () => null, style: {} }),
  addEventListener: () => {},
};
global.fetch = () => new Promise(() => {}); /* never resolves: wire*() stay inert, exports still land */
require(path.join(ROOT, "assets/js/features.js"));
const F = global.CDEFeatures;
ok(!!F, "features.js exposes CDEFeatures");

/* --- 1. verdict card renders with the page's exact verdict text --- */
function stubCtx() {
  const texts = [];
  return {
    texts, fillStyle: "", font: "", textBaseline: "",
    fillRect() {},
    fillText(t) { texts.push(String(t)); },
    measureText(t) { const size = parseInt((this.font.match(/(\d+)px/) || [0, 32])[1], 10); return { width: String(t).length * size * 0.52 }; },
  };
}
const EXPECT = { s: ["✅ SAFE", "Safe for dogs in the stated portions"], m: ["⚠️ CAUTION", "Caution — small amounts only, or avoid"], t: ["❌ TOXIC", "Toxic — never feed"] };
for (const v of ["s", "m", "t"]) {
  const food = FOODS.find(f => f.v === v);
  const ctx = stubCtx();
  const out = F.drawCard(ctx, food, 1200, 630);
  ok(out.verdictText === EXPECT[v][0], `card verdict label exact for ${food.n} (${v})`);
  ok(out.shortText === `${food.n} — ${EXPECT[v][1]}`, `card verdict short exact for ${food.n}`);
  ok(ctx.texts.some(t => t.includes("CanDogsEat")), `card carries site name for ${food.n}`);
  ok(out.questionLines.join(" ").toLowerCase().includes(`can dogs eat ${food.n.toLowerCase()}?`), `card question names the food for ${food.n}`);
  const joined = out.whyLines.join(" ").replace(/…$/, "");
  ok(food.why.startsWith(joined), `card why is verbatim page text (prefix) for ${food.n}`);
  ok(out.whyLines.every(ln => food.why.includes(ln.replace(/…$/, "")) || joined === ln), `card why lines drawn from page text for ${food.n}`);
}

/* --- 2. planner: safe-only, verbatim portions, honest exclusions --- */
for (const size of ["small", "medium", "large"]) {
  const pool = F.plannerPool(FOODS, size);
  ok(pool.length > 0, `planner pool non-empty for ${size}`);
  ok(pool.every(f => f.v === "s"), `planner pool is SAFE-only for ${size}`);
  ok(pool.every(f => f.por && f.por[size] && f.por[size] !== "skip"), `planner pool portions exist for ${size}`);
  ok(pool.every(f => f.amt.includes(f.por[size])), `planner portions verbatim substrings of source for ${size}`);
  ok(!pool.some(f => f.s === "chocolate" || f.s === "grapes" || f.s === "cheese"), `planner never offers toxic/moderation for ${size}`);
}
const safeNoPor = FOODS.filter(f => f.v === "s" && !Object.keys(f.por || {}).length);
ok(safeNoPor.every(f => !F.plannerPool(FOODS, "small").includes(f) && !F.plannerPool(FOODS, "large").includes(f)),
  "safe foods without per-size portions are excluded from the planner");

const picks = F.plannerPool(FOODS, "small").slice(0, 3).map(f => f.s);
const rot = F.buildRotation(FOODS, picks, "small");
ok(rot.length === 7, "rotation covers exactly 7 days");
ok(rot.every(d => { const f = FOODS.find(x => x.s === d.slug); return f.v === "s" && d.portion === f.por.small; }),
  "every rotation portion is the food's verbatim published portion");
ok(F.buildRotation(FOODS, ["chocolate", "grapes"], "small").length === 0, "rotation refuses toxic picks");
ok(F.buildRotation(FOODS, [], "small").length === 0, "rotation with no picks is empty (no invented plan)");

console.log(`JS: ${passed} passed, ${failed} failed`);
process.exit(failed ? 1 : 0);
