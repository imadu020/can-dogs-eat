# CanDogsEat — launch chain owed (as of 7 Dec 2026)

Repo is complete and committed locally. The following steps need Imad's signed-in Chrome / fleet accounts (standard chain — do not stall the build on them):

1. **GitHub repo** `imadu020/can-dogs-eat` — create (PAT cannot create repos; cloud-browser step), then push this repo (branch `main`).
2. **Cloudflare Pages** project `candogseat` (or chosen name) — legacy flow, production branch `main`, framework None, build command EMPTY, output `/`. If the project name is not `candogseat`, update `BASE` in build.py and rebuild before pushing. Confirms the live URL.
3. **IndexNow** — key file `b7f3c9a14e5d4c02a98f6d31e7b05ca4.txt` is in the repo root; submit all sitemap URLs once live.
4. **GSC** property for the live domain + submit sitemap (verification meta already in every head — fleet account token).
5. **Bing** Webmaster add/verify + sitemap (msvalidate meta already in head).
6. **GA4** property in account "Imad's Websites" (417567704) → add the gtag block at the marked placeholder in build.py `head()`, rebuild, push.
7. **Adsterra** registration (adult OFF; Native + 300×250 + 728×90 + Smartlink) → paste invoke keys into `assets/js/ads.js` slots + add the labelled Smartlink to the footer in build.py, rebuild, push.
8. **WebMint hub card** — add CanDogsEat to webmintpk.pages.dev (next free card number) + fleet-directory entries on sibling sites at their next rebuild.
9. **60-day proof test** (from the research report): pass = ≥50K GSC impressions + ≥20 food pages in top 10 by day 60 → scale to 700 foods + "can cats eat" section + Spanish. Fail (<10K impressions despite full indexing) = pivot the same engine to Cooking Times & Temperatures (halal Top-10 #3).
