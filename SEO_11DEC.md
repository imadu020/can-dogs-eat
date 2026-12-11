# Can Dogs Eat? — SEO / Query Pass (11 Dec 2026, after REVIEW_11DEC.md)

Live: https://can-dogs-eat.pages.dev · Branch main · No verdict, portion or data change
(`data_foods.py` zero-diff); ads untouched (no Adsterra keys exist, slots stay empty,
no Popunder/Social Bar). Ranking #1 is the aim, never promised.

## Audit (before)
Already strong from today's masterpiece pass: 359 pages, titles ≤60, descriptions
140–160, canonical + OG + Twitter on every indexable page, FAQ/Breadcrumb/WebSite
schema, sitemap 358 = exact indexable set, robots allow-all + sitemap line, one H1
per page, alt on images, disclaimer 359/359.
Gaps found: (1) food-page H2s generic ("How much can a dog eat?") — not query-led;
(2) related-foods always the first 6 of each category → inbound internal links per
food page min 2 / median 2 / max 59 (most pages near-orphaned beyond A–Z+category);
(3) no sitemap lastmod; (4) no WebPage/ItemList schema, breadcrumbs skipped the
category level; (5) OG image had no dimensions/alt; (6) common query synonyms
(yoghurt, gum, eggs, salmon, bones…) missing from search aliases, and exact-alias
matches did not rank first in instant search.

## Fixes shipped (build.py + search.js, all 359 pages rebuilt)
- Query-led H2s on all 339 food pages: "Is {food} safe/toxic to dogs?",
  "How much {food} can a dog eat?", "How to prepare {food} for a dog" /
  "How to keep {food} away from your dog" (toxic), "My dog ate {food} — what to do now".
- FAQ per food 3 → 4: emergency question rephrased "My dog ate {food} — what should
  I do?", plus preparation question; every answer verbatim from the food's own data
  (visible FAQ == FAQPage schema, as before).
- Internal linking: related foods now rotate cyclically within category → inbound
  links per food page min 8 / median 8 / max 11 (was 2/2/59). Contextual links from
  each food page to the portion calculator (safe/caution) and the "my dog ate
  something" checker (all verdicts).
- Schema: WebPage (name/description/url/inLanguage/dateModified 2026-12-11/isPartOf)
  on all 358 indexable pages; ItemList on toxic page (exactly 72) and all 10
  category pages; food breadcrumbs now Home → Category → Food. All JSON-LD parses.
- Sitemap: `<lastmod>2026-12-11</lastmod>` on all 358 URLs (the verdict-checked
  date — honest, not auto-bumped). URL set still exact, 404 excluded.
- OG/Twitter image width/height/alt declared. Homepage H2 → "Can dogs eat…? Most
  asked foods"; A–Z title → "Can Dogs Eat…? A–Z List of 339 Foods | CanDogsEat".
- Meta descriptions: "…what to do if your dog ate it" (query phrasing), still 140–160.
- Search aliases added (existing foods only): yoghurt→Yogurt, gum→Chewing Gum,
  eggs→Eggs (Cooked), salmon→Salmon (Cooked), bones/chicken bones→Cooked Bones,
  mushroom→Mushrooms, tomato→Tomatoes, potato→Potatoes, rice→White Rice.
  Instant search now ranks exact name/alias matches first (gum → Chewing Gum TOXIC
  before Gummy Bears; rice → White Rice first).

## Own-result evidence (recomputed, not claimed)
- Counts exact: 339 foods = 112 safe / 155 caution / 72 toxic; 359 pages;
  sitemap 358 == indexable page set exactly; 0 broken internal links.
- Disclaimer 359/359 pages; emergency numbers on 72/72 toxic pages.
- Ad slots unchanged: page-top 359, page-bottom 359, food-after-why 339,
  checker-after 2, toxic-after-table 1 — all still empty, `ads.js` zero-diff.
- Tests 1892 → 1903/1903 (11 new: inbound-link floor, sitemap lastmod, query H2s,
  WebPage/breadcrumb/FAQ schema, ItemList counts, OG dimensions).
- Search simulation: grapes→TOXIC, yoghurt→Yogurt safe, gum→Chewing Gum toxic,
  eggs→Eggs (Cooked), salmon→Salmon (Cooked) with Raw toxic second, bones→Cooked
  Bones toxic, scallions→Green Onions toxic, sultanas→Raisins toxic, hummus→TOXIC.

## Competitor note (ideas only)
AKC/PetMD/PetPlace/Adopt-a-Pet rank on authority articles with "what to do if your
dog ate it" + toxic-list intent; this site's edge stays the 339-food database with
verdict-first pages, checker, calculator, sweep and planner. This pass aligns its
headings/FAQ/schema to those same query intents without copying content or clutter.
No doorway pages, no keyword stuffing, no invented verdicts.

## Parked / owed (honest)
- GSC + Bing Webmaster property/sitemap submission: PARKED (owner-Chrome chain;
  verification metas already in every head). No GSC query data exists yet, so this
  pass is query-intent-led, not Search-Console-led — re-run against real queries
  once the property is connected.
- Adsterra registration/keys, GA4 property, WebMint hub card: still owed (CHAIN_OWED.md).
- Rendered-device visual pass: owner's rendered-eye verdict governs.
- IndexNow: submitted after deploy (see commit report).

## Top 5 how-to queries this site now answers directly
1. "Can dogs eat {food}?" — 339 verdict-first pages (title/H1/FAQ).
2. "My dog ate {food} — what should I do?" — H2 + FAQ + checker, emergency numbers.
3. "How much {food} can a dog eat?" — H2 + FAQ + portion calculator by weight.
4. "What foods are toxic to dogs?" — /toxic-foods/ list (72) + ItemList schema + danger sweep.
5. "How should I prepare {food} for my dog?" — H2 + FAQ on every safe/caution page.

Halal: dog-food safety information only; alcohol entries are toxic warnings, never promotion.
