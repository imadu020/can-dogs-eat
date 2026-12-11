# Can Dogs Eat? — Deep Review + Six-Axis Build (11 Dec 2026, queue #52)

Live: https://can-dogs-eat.pages.dev · Repo: ~/workspace/can-dogs-eat (branch main) · Colour #00E676 on white (unchanged)

## Phase 1 — Deep review (coverage exact)
- **Inventory: 339/339 foods reviewed** (112 safe · 155 caution · 72 toxic after corrections; was 112/161/66). 359 HTML pages, sitemap 358 URLs = exact page set (404 excluded), 0 broken internal links.
- **Verdict check 339/339** against authoritative veterinary sources: ASPCA Animal Poison Control people-foods list (https://www.aspca.org/pet-care/aspca-poison-control/people-foods-avoid-feeding-your-pets), Merck Veterinary Manual grape/raisin/tamarind toxicosis (https://www.msdvetmanual.com/toxicology/food-hazards/grape-raisin-and-tamarind-vitis-spp-tamarindus-spp-toxicosis-in-dogs), AKC/PetMD grapefruit guidance (flesh not toxic, peel/rind toxic — site's caution verdict stands), plus the site's existing ASPCA/AKC/PetMD/VCA basis. Famous toxics all unambiguous TOXIC + emergency guidance: grapes, raisins, currants, tamarind, xylitol, chocolate, cocoa, onions, garlic, leeks, chives, shallots, green onions, macadamia, avocado, alcohol (beer/wine/spirits), caffeine, cooked bones, raw dough, nutmeg.
- **Defect found — danger understated by labelling:** the middle verdict read "IN MODERATION / Safe only in moderation" in banner, title, search, checker and share card, yet 33 of those foods' own portion text says "None deliberately". A stranger could read "safe" and feed bacon, walnuts, raw eggs etc.
- **Defect found — inconsistent composites:** pesto/salsa/kimchi/curry/stuffing/garlic bread/pizza were TOXIC for their allium content, but six standard-recipe allium composites sat in moderation.
- **Truth audit:** not-a-vet disclaimer present on 359/359 pages (now test-enforced); emergency numbers ASPCA (888) 426-4435 / Pet Poison Helpline (855) 764-7661 on every toxic page + checker + sweep; checked-date updated to 11 December 2026; sources list now names Pet Poison Helpline + Merck alongside ASPCA/AKC/PetMD/VCA.
- **Stranger test (PC + mobile, code/render level):** search simulation 10/10 (grapes, xylitol, onion, hummus, chocolate, banana, scallions→green onions, sultanas→raisins, macadamia, peanut) with verdict shown in results; checker/calculator/sweep/planner data == source (test sweep 339/339); inputs ≥16px; overflow-x clipped, tables scroll, nav scrolls on mobile.
- **Competitor analysis (ideas only):** AKC/PetMD per-food libraries (authority, no database), smaller checker sites (74–104 foods, traffic-light, fridge chart). This site already exceeds them: 339 foods, checker, portion calculator, danger sweep + fridge card, treat planner, share cards. Gap adopted: a "caution / best avoided" middle label (competitors' 4-level honesty) instead of "safe in moderation". No clutter copied.

## Phase 2 — Six-axis build
1. **Verdict corrections (6 flips, moderation → TOXIC):** Hummus (garlic), Ranch Dressing (onion/garlic powder), Gravy (onion base), Tacos (onion/garlic seasoning), Dumplings (chive/garlic/spring onion), Jerky (Human) (garlic/onion marinade). Each rewritten unambiguous NO with allium symptoms (delayed 1–5 day anaemia) + calibrated action (lick = monitor; more/small dog = vet/poison line now, watch 5 days) + emergency banner. Safe separate foods (plain chickpeas, unseasoned meat) named as different foods, not exceptions.
2. **Middle verdict relabelled** IN MODERATION → **CAUTION — "small amounts only, or avoid (see below)"** across banner, cards, chips, search, checker, share card, planner, About. About now warns: never read caution as a green light; some caution portions are honestly none.
3. **Interface/animation:** existing winner-craft design retained (deep-green hero, verdict discs, banding, reduced-motion, focus rings); labels updated in place, identity colour byte-identical.
4. **Working:** build clean; tests expanded 788 → **1892/1892** (flips + famous toxics + title/description/disclaimer windows on every page).
5. **Mobile:** ≥44px touch targets added (nav links, food chips, search rows, sweep labels, planner picks, planner size select); inputs already ≥16px; no-overflow rules retained.
6. **SEO:** all 359 titles ≤60 chars (was 124 over); all 358 indexable descriptions 140–160 chars (was 359 outside); FAQPage + Breadcrumb + WebSite schema retained; sitemap exact; toxic count in title/FAQ now derived, not hardcoded 66; IndexNow key present (submission after deploy).
7. **Ads:** settled slots unchanged (page-top, food-after-why, checker-after, toxic-after-table, page-bottom), still EMPTY — no CanDogsEat keys exist in the Adsterra inventory, none invented; no Popunder/Social Bar; no Smartlink (no genuine-download surface wired; share-card download is not monetised).

## Deferrals / owed (unchanged, from CHAIN_OWED.md)
- Adsterra registration + keys, GA4 property, GSC/Bing sitemap submission, WebMint hub card — owner-Chrome/fleet chain, not blocking.
- Rendered-device visual pass by owner (his rendered-eye verdict governs).
- 60-day proof test per research report.

## Halal
Dog-food safety information only; no haram content or earning surface. Alcohol entries exist solely as toxic warnings.
