/* Node tests for UNKNOWN-never-safe search/checker/calculator (20 Dec 2026).
   Runs the real assets/js/search.js + tools.js against foods.json with
   minimal DOM stubs. Run via tests/run_tests.py or: node tests/test_unknown.js */
const fs = require("fs");
const path = require("path");
const ROOT = path.dirname(__dirname);
const FOODS = JSON.parse(fs.readFileSync(path.join(ROOT, "assets/data/foods.json"), "utf8"));

let passed = 0, failed = 0;
function ok(cond, name) {
  if (cond) passed++;
  else { failed++; console.log("FAIL:", name); }
}

class El {
  constructor(id) {
    this.id = id || ""; this.value = ""; this._html = ""; this.children = [];
    this.listeners = {}; this.className = ""; this.type = ""; this.textContent = "";
  }
  set innerHTML(v) { this._html = v; if (!v) this.children = []; }
  get innerHTML() {
    return this._html + this.children.map((c) => c._html || c.textContent || "").join("");
  }
  addEventListener(t, fn) { (this.listeners[t] = this.listeners[t] || []).push(fn); }
  dispatch(t, ev) { (this.listeners[t] || []).forEach((fn) => fn(ev || { preventDefault() {} })); }
  appendChild(c) { this.children.push(c); return c; }
  click() { this.dispatch("click"); }
  scrollIntoView() {}
  querySelector() { return null; }
}

const els = {};
["food-search", "search-results", "ate-search", "ate-results", "ate-plan",
 "calc-search", "calc-results", "calc-food-name", "calc-weight", "calc-unit",
 "calc-go", "calc-plan"].forEach((id) => { els[id] = new El(id); });
els["calc-unit"].value = "kg";

global.window = globalThis;
global.document = {
  getElementById: (id) => els[id] || null,
  createElement: () => new El(),
};
global.location = { search: "", href: "" };
global.fetch = () => Promise.resolve({ json: () => Promise.resolve(FOODS) });

eval(fs.readFileSync(path.join(ROOT, "assets/js/search.js"), "utf8"));
eval(fs.readFileSync(path.join(ROOT, "assets/js/tools.js"), "utf8"));

function type(el, q) { el.value = q; el.dispatch("input"); }

(async () => {
  await new Promise((r) => setTimeout(r, 20));
  const box = els["search-results"];

  type(els["food-search"], "rambutan xyz");
  ok(box.innerHTML.includes("UNKNOWN") && box.innerHTML.includes("Unknown never means safe"),
     "search unknown food => UNKNOWN, never safe");
  ok(box.innerHTML.includes("(888) 426-4435") && box.innerHTML.includes("(855) 764-7661"),
     "search unknown => ASPCA + Pet Poison numbers");
  ok(!box.innerHTML.includes("sr-verdict\">Safe"), "search unknown => no Safe verdict");

  type(els["food-search"], "chocolate-covered raisins");
  ok(box.innerHTML.includes("toxic-alert") && !box.innerHTML.includes("Soda"),
     "chocolate-covered raisins => toxic alert, not Soda via 'cola' substring");

  type(els["food-search"], "peanut butter with xylitol");
  ok(box.innerHTML.includes("toxic-alert") && box.innerHTML.includes("xylitol"),
     "peanut butter with xylitol => toxic alert overrides caution match");

  type(els["food-search"], "onion rings");
  ok(box.innerHTML.includes("toxic-alert"), "onion rings => onion-family toxic alert");

  type(els["food-search"], "sugar-free peanut butter");
  ok(box.innerHTML.includes("toxic-alert") && box.innerHTML.includes("may contain xylitol"),
     "sugar-free => possible-xylitol alert");

  type(els["food-search"], "grapefruit");
  ok(!box.innerHTML.includes("toxic-alert") && box.innerHTML.includes("grapefruit"),
     "grapefruit => no grape alert (word boundary), exact caution match");

  type(els["food-search"], "eggshell");
  ok(box.innerHTML.includes("UNKNOWN") && !box.innerHTML.includes("Eggs (Cooked)"),
     "eggshell => UNKNOWN, not safe Eggs via alias substring");

  type(els["food-search"], "bananas");
  ok(box.innerHTML.includes("bananas") && !box.innerHTML.includes("unknown-box"),
     "exact safe food still found");

  global.location.href = "";
  els["food-search"].value = "banan";
  els["food-search"].dispatch("keydown", { key: "Enter", preventDefault() {} });
  ok(global.location.href === "", "Enter on partial match does not jump to a similar food");
  els["food-search"].value = "chocolate";
  els["food-search"].dispatch("keydown", { key: "Enter", preventDefault() {} });
  ok(global.location.href === "/foods/chocolate/", "Enter on exact match opens that food");

  type(els["ate-search"], "mystery berry");
  ok(els["ate-results"].innerHTML.includes("UNKNOWN") &&
     els["ate-results"].innerHTML.includes("Unknown never means safe"),
     "checker unknown food => UNKNOWN with emergency guidance");

  type(els["ate-search"], "rice pudding with raisins");
  ok(els["ate-results"].innerHTML.includes("toxic-alert"),
     "checker mixed dish with raisins => toxic alert, not plain-rice safe");

  type(els["ate-search"], "bananas");
  const bananaBtn = els["ate-results"].children.find((c) => c.innerHTML.includes("Bananas"));
  ok(!!bananaBtn, "checker lists exact banana match");
  if (bananaBtn) bananaBtn.click();
  ok(els["ate-plan"].innerHTML.includes("SAFE") &&
     els["ate-plan"].innerHTML.includes("Plain food only"),
     "checker safe verdict carries plain-food ingredient caveat");

  type(els["calc-search"], "unknownfood");
  els["calc-weight"].value = "10";
  els["calc-go"].click();
  ok(els["calc-plan"].innerHTML.includes("UNKNOWN") &&
     !els["calc-plan"].innerHTML.includes("Suggested portion"),
     "calculator unknown food => UNKNOWN, no portion invented");

  type(els["calc-search"], "chocolate");
  const chocBtn = els["calc-results"].children.find((c) => c.innerHTML.includes("Chocolate"));
  if (chocBtn) chocBtn.click();
  els["calc-go"].click();
  ok(els["calc-plan"].innerHTML.includes("no safe portion"),
     "calculator toxic food => no safe portion");

  console.log(`UNKNOWN-JS: ${passed} passed, ${failed} failed`);
  process.exit(failed ? 1 : 0);
})();
