# CanDogsEat — can dogs eat…?

Verdict database answering "can dogs eat X?" for **339 human foods**: ✅ Safe (112) · ⚠️ In moderation (161) · ❌ Toxic (66).
Halal Top-10 build #1 (owner order 7 Dec 2026). Research basis: `~/workspace/research_notes/global-top10-halal-20261207/report.md`.

- **Brand:** CanDogsEat · **Colour:** hard spring green `#00E676` (accent-dark `#00733A`) on pure white.
- **Assumed URL:** https://candogseat.pages.dev (BASE in build.py — confirm at Pages project creation; if the project name differs, change BASE and rebuild).
- **Build:** `python3 build.py` → 355 HTML pages + sitemap (354 URLs) + `assets/data/foods.json` (drives the instant search).
- **Data:** `data_foods.py` — every entry carries verdict, why, portion, preparation, and (for toxics) symptoms + action. Verdicts cross-checked against ASPCA Animal Poison Control, AKC, PetMD and VCA guidance, 7 Dec 2026. Toxic precision notes: chocolate/grapes/raisins/currants/xylitol/alliums/macadamia/avocado/alcohol/caffeine/cooked bones/raw yeast dough/nutmeg all ❌; tamarind ❌ per Merck Veterinary Manual (tartaric acid, grouped with grape/raisin toxicosis); raw salmon ❌ (salmon poisoning disease).
- **Structure:** homepage with instant search (no reload, alias-aware: scallions→green onions, aubergine→eggplant, courgette→zucchini) · one page per food (giant verdict banner, why, how much, preparation, "already ate it" symptoms + action, FAQPage JSON-LD from real Q&As, related foods) · 10 category pages · A–Z index · Toxic Foods master page with emergency banner (ASPCA 888-426-4435 / Pet Poison Helpline 855-764-7661) · About (sources & method) · Privacy · noindex 404. Disclaimer on every food page and in every footer.
- **Ads:** fleet-standard slots (page-top 728×90, page-bottom 300×250 + Native) present but EMPTY until Adsterra registration — no popunder, no social bar. Smartlink not yet added to footer (add with Adsterra wiring).
- **Verification (7 Dec 2026):** build clean; every food page checked for disclaimer + FAQ LD + verdict banner (339/339); verdict spot-check 25/25 against ASPCA/AKC expectations incl. all famous toxics; instant-search simulation 10/10 queries correct incl. aliases; local HTTP render check 200 on /, /foods/chocolate/, /a-z/, /toxic-foods/.
- **Launch chain still owed:** see CHAIN_OWED.md.
