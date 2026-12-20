#!/usr/bin/env python3
"""CanDogsEat test suite.

Baseline (the Wave-1 37-check verification, reproduced): checker data ==
source for sample foods across all 3 verdicts + full 339-food sweep +
every calculator portion phrase a verbatim substring of its source text.

Beyond-Winners additions: verdict-card wiring on all 339 food pages +
checker; danger sweep covers exactly the toxic set with verbatim
what-to-do notes; planner page honesty numbers; JS behaviour tests
(tests/test_features.js, run under node).

Run: python3 tests/run_tests.py
"""
import html as html_mod
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import build as B  # noqa: E402  (module import does not run build())
from data_foods import FOODS as SRC  # noqa: E402

passed = failed = 0


def ok(cond, name):
    global passed, failed
    if cond:
        passed += 1
    else:
        failed += 1
        print("FAIL:", name)


def read(rel):
    with open(os.path.join(ROOT, rel)) as fh:
        return fh.read()


DATA = json.loads(read("assets/data/foods.json"))
BY_SLUG = {f["s"]: f for f in DATA}
SRC_BY_NAME = {f["n"]: f for f in SRC}

# ---------------- baseline: dataset integrity ----------------
ok(len(DATA) == 339, "foods.json holds 339 foods")
for v, n in (("s", 112), ("m", 155), ("t", 72)):
    ok(sum(1 for f in DATA if f["v"] == v) == n, f"verdict count {v} == {n}")

SAMPLES = ["Bananas", "Blueberries", "Carrots", "Cheese", "Yogurt", "Chocolate", "Grapes", "Xylitol (Birch Sugar)"]
ok({SRC_BY_NAME[n]["v"] for n in SAMPLES} == {"s", "m", "t"}, "baseline samples span all 3 verdicts")
for name in SAMPLES:
    src = SRC_BY_NAME[name]
    got = BY_SLUG[src["slug"]]
    ok(got["why"] == src["w"] and got["amt"] == src["a"] and got["prep"] == src["p"],
       f"checker data == source (why/amt/prep): {name}")
    ok(got["sym"] == B.resolved_symptoms(src) and got["act"] == B.resolved_action(src),
       f"checker data == source (sym/act resolved as pages): {name}")

sweep_bad = []
for src in SRC:
    got = BY_SLUG.get(src["slug"])
    if not got or got["n"] != src["n"] or got["v"] != src["v"] or got["why"] != src["w"] \
            or got["amt"] != src["a"] or got["prep"] != src["p"] \
            or got["sym"] != B.resolved_symptoms(src) or got["act"] != B.resolved_action(src):
        sweep_bad.append(src["n"])
ok(not sweep_bad, f"full 339-food sweep: foods.json == source for every food {sweep_bad[:3]}")

for src in SRC:
    por = BY_SLUG[src["slug"]]["por"]
    ok(all(phrase in src["a"] for phrase in por.values()),
       f"calculator phrases verbatim substrings of source: {src['n']}")
ok(sum(1 for f in DATA if f["por"]) == 189, "189 foods carry per-size portions")

# ---------------- feature 1: verdict cards ----------------
for src in SRC:
    page = read(f"foods/{src['slug']}/index.html")
    ok(f'data-card-slug="{src["slug"]}"' in page and "/assets/js/features.js" in page,
       f"verdict card button wired on food page: {src['n']}")
tools_js = read("assets/js/tools.js")
ok('id="ate-card-btn"' in tools_js and "window.CDECard" in tools_js, "checker result offers the verdict card")
for rel in ("my-dog-ate/index.html", "index.html"):
    ok("/assets/js/features.js" in read(rel), f"features.js loaded on checker page: {rel}")
feat = read("assets/js/features.js")
ok('createElement("canvas")' in feat and "toBlob" in feat and 'a.download = "candogseat-" + f.s + "-verdict.png"' in feat,
   "card renders to canvas and downloads as PNG")
ok('var BRAND = "#00E676"' in feat, "card uses the site colour #00E676")

# ---------------- feature 2: household danger sweep ----------------
sweep = read("danger-sweep/index.html")
tick_slugs = re.findall(r'class="sweep-tick" data-slug="([^"]+)"', sweep)
toxic_slugs = sorted(f["s"] for f in DATA if f["v"] == "t")
ok(sorted(tick_slugs) == toxic_slugs and len(tick_slugs) == 72, "sweep covers exactly the 72-food toxic set")
for f in DATA:
    if f["v"] != "t":
        continue
    ok(f["act"] in sweep or html_mod.escape(f["act"]) in sweep,
       f"sweep carries verbatim what-to-do note: {f['n']}")
ok('id="fridge-card"' in sweep and 'id="fridge-list"' in sweep and 'id="fridge-print"' in sweep,
   "sweep ends in a fridge card with print button")
ok("@media print" in sweep and "visibility: hidden" in sweep, "fridge card has print CSS")
ok("saved on this device only" in sweep.lower() or "this device only" in sweep, "sweep ticks labelled device-only")
ok('cde-danger-sweep' in feat and "localStorage" in feat, "sweep ticks persist in localStorage")
ok('href="/danger-sweep/"' in read("toxic-foods/index.html"), "sweep linked from the toxic master page")
ok('href="/danger-sweep/"' in read("index.html"), "sweep linked from the homepage")

# ---------------- feature 3: treat planner ----------------
planner = read("treat-planner/index.html")
ok('id="planner-foods"' in planner and 'id="planner-size"' in planner and 'id="planner-plan"' in planner
   and 'id="planner-build"' in planner, "planner page carries the full planner UI")
safe = [f for f in DATA if f["v"] == "s"]
with_por = [f for f in safe if f["por"]]
ok(f"{len(with_por)} publish a per-size portion" in planner and f"The other {len(safe) - len(with_por)} safe foods" in planner,
   "planner page states the honest exclusion count from the data itself")
ok("never offered as treats" in planner, "planner page states toxic/moderation are never offered")
ok("cde-treat-plan" in feat, "saved plan persists in localStorage (device-only labelled on the page)")
ok("this device only" in planner, "planner labelled device-only")

# ---------------- standing rules ----------------
css = read("assets/css/style.css")
ok("--accent:#00E676" in css, "site colour #00E676 untouched in CSS")
ok("site-footer" in sweep and B.DISCLAIMER[:60] in sweep and B.DISCLAIMER[:60] in planner,
   "new pages carry the standard footer + disclaimer")
ok(read("foods/apples/index.html").count('data-slot="native"') == 1,
   "exactly one Native ad slot near the verdict on food pages")

# ---------------- 11 Dec deep review: verdict corrections + SEO windows ----------------
FLIPPED = ["Hummus", "Ranch Dressing", "Gravy", "Tacos", "Dumplings", "Jerky (Human)"]
for name in FLIPPED:
    src = SRC_BY_NAME[name]
    ok(src["v"] == "t" and src["a"].startswith("None") and "s" in src and "d" in src,
       f"allium composite is TOXIC with symptoms+action: {name}")
    page_html = read(f"foods/{src['slug']}/index.html")
    ok("TOXIC" in page_html and "888) 426-4435" in page_html,
       f"flipped page shows TOXIC + emergency guidance: {name}")
for name in ["Grapes", "Raisins", "Currants", "Chocolate", "Cocoa Powder", "Xylitol (Birch Sugar)",
             "Onions", "Garlic", "Macadamia Nuts", "Avocado", "Tamarind"]:
    ok(SRC_BY_NAME[name]["v"] == "t", f"famous toxic stays TOXIC: {name}")
import glob as _glob
for rel in sorted(set(_glob.glob("**/index.html", recursive=True, root_dir=ROOT)) | {"index.html"}):
    h = read(rel)
    t = re.search(r"<title>([^<]*)</title>", h).group(1)
    d = re.search(r'name="description" content="([^"]*)"', h).group(1)
    ok(len(t) <= 60, f"title <=60: {rel} ({len(t)})")
    ok(140 <= len(d) <= 160, f"description 140-160: {rel} ({len(d)})")
    ok("not veterinary advice" in h, f"not-a-vet disclaimer present: {rel}")
ok("Safe only in moderation" not in read("index.html"), "moderation no longer labelled 'safe'")

# ---------------- 11 Dec SEO/query pass ----------------
import collections as _col
_inb = _col.Counter()
for _rel in _glob.glob("**/*.html", recursive=True, root_dir=ROOT):
    for _h in set(re.findall(r'href="(/foods/[^"]+/)"', read(_rel))):
        _inb[_h] += 1
ok(len(_inb) == 339 and min(_inb.values()) >= 8,
   f"every food page has >=8 inbound internal links (min {min(_inb.values())})")
_sm = read("sitemap.xml")
ok(_sm.count("<url>") == 360 and _sm.count("<lastmod>2026-12-20</lastmod>") == 360,
   "sitemap: 360 URLs, all with lastmod = page-modified date")
for _name, _h2 in (("Grapes", "Is grapes toxic to dogs?"), ("Bananas", "Is bananas safe for dogs?")):
    _src = SRC_BY_NAME[_name]; _html = read(f"foods/{_src['slug']}/index.html")
    ok(_h2 in _html and f"My dog ate {_name.lower()} — what to do now" in _html
       and f"How much {_name.lower()} can a dog eat?" in _html,
       f"query-led H2s on food page: {_name}")
    ok('"@type": "WebPage"' in _html and '"dateModified": "2026-12-20"' in _html
       and _html.count('"@type": "ListItem"') >= 3,
       f"WebPage schema + 3-level breadcrumb: {_name}")
    ok(_html.count('"@type": "Question"') == 4, f"4 FAQs (incl. preparation) in schema: {_name}")
ok('"@type": "ItemList"' in read("toxic-foods/index.html")
   and '"numberOfItems": 72' in read("toxic-foods/index.html"),
   "toxic page ItemList schema covers exactly 72")
ok(all('"@type": "ItemList"' in read(f"category/{c}/index.html")
       for c in ("fruits", "vegetables", "meats", "dairy", "grains", "nuts", "snacks", "drinks", "pantry", "meals")),
   "ItemList schema on all 10 category pages")
ok('og:image:width" content="1200"' in read("index.html"), "OG image dimensions declared")

# ---------------- JS behaviour tests ----------------
r = subprocess.run(["node", os.path.join(ROOT, "tests/test_features.js")],
                   capture_output=True, text=True)
print(r.stdout.strip())
ok(r.returncode == 0, "node feature tests pass")
r2 = subprocess.run(["node", os.path.join(ROOT, "tests/test_unknown.js")],
                    capture_output=True, text=True)
print(r2.stdout.strip())
ok(r2.returncode == 0, "node UNKNOWN-never-safe tests pass")

# ---------------- 20 Dec accuracy wave: unknown / severity / ads ----------------
_home = read("index.html")
ok("UNKNOWN" in _home and "unknown never means safe" in _home.lower(),
   "homepage states unknown-never-safe rule by the search")
ok(_home.count('data-slot="native"') == 1 and "popunder" not in _home.lower(),
   "homepage: one Native slot, no popunder")
for _rel in ("index.html", "my-dog-ate/index.html", "portion-calculator/index.html",
             "toxic-foods/index.html", "foods/chocolate/index.html", "foods/bananas/index.html"):
    _h = read(_rel)
    ok(_h.count('data-slot="native"') == 1, f"one Native slot only: {_rel}")
    _srcs = re.findall(r'<script src="([^"]+)"', _h)
    ok(len(_srcs) == len(set(_srcs)), f"no duplicate script tags: {_rel}")
_ads = read("assets/js/ads.js")
ok('"native": ""' in _ads and "page-top" not in _ads and "page-bottom" not in _ads,
   "ads config: single empty native slot (key still owed, nothing invented)")
_toxic = read("toxic-foods/index.html")
ok("Severity: who to call" in _toxic and "xylitol" in _toxic.lower()
   and "never wait for symptoms" in _toxic,
   "toxic page: severity / call-now guidance")
_about = read("about/index.html")
ok("UNKNOWN" in _about and "aspca.org" in _about and "petpoisonhelpline.com" in _about,
   "about: UNKNOWN state + linked ASPCA/Pet Poison sources")
_banana = read("foods/bananas/index.html")
ok("Plain food only" in _banana and "aspca.org" in _banana,
   "safe food page: plain-food caveat + source links")
ok("UNKNOWN" in read("404.html"), "404 carries unknown-never-safe guidance")
for _name in ("Beer", "Coffee", "Raw Bread Dough", "Cooked Bones", "Sugar-Free Candy", "Chewing Gum"):
    ok(SRC_BY_NAME[_name]["v"] == "t", f"core toxic stays TOXIC: {_name}")

print(f"\nTOTAL: {passed} passed, {failed} failed")
sys.exit(1 if failed else 0)
