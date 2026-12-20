#!/usr/bin/env python3
"""CanDogsEat — can dogs eat…? Verdict database for 300+ human foods.
Static build, fleet pattern. Colour #00E676 (hard spring green) on pure white.
Verdicts cross-checked against ASPCA Poison Control, AKC, PetMD and VCA
guidance — see data_foods.py. Checked 7 December 2026.
Live Pages project "can-dogs-eat" — confirmed 7 Dec 2026."""
import json, os, re

from data_foods import FOODS

BASE = "https://can-dogs-eat.pages.dev"
ROOT = os.path.dirname(os.path.abspath(__file__))
CHECKED = "11 December 2026"
CHECKED_ISO = "2026-12-11"  # verdicts checked this date
PAGE_MODIFIED_ISO = "2026-12-20"  # sitemap lastmod + schema dateModified (accuracy wave: unknown-never-safe)
INDEXNOW_KEY = "b7f3c9a14e5d4c02a98f6d31e7b05ca4"
DISCLAIMER = ("CanDogsEat is general information drawn from published veterinary guidance "
              "(ASPCA Animal Poison Control, Pet Poison Helpline, the Merck Veterinary Manual, the AKC, PetMD and VCA). It is not veterinary advice "
              "and does not replace your own vet. If your dog has eaten something toxic, call your "
              "vet or a poison line immediately — ASPCA Poison Control (888) 426-4435, Pet Poison "
              "Helpline (855) 764-7661.")
# ------------------------------------------------------------ SVG icon system
# Design elevation (7 Dec 2026): emoji is no longer iconography. One stroke
# style (2.4 round-cap strokes), rendered as inline SVG in verdict-tinted
# discs (.v-ico / .h-ico in style.css). Emoji may remain only inside body-copy
# sentences and the canvas share-card (a generated content image).
def _svg(paths, filled=False):
    if filled:
        return ('<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true" focusable="false">'
                + paths + "</svg>")
    return ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" '
            'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">'
            + paths + "</svg>")


ICON_CHECK = _svg('<path d="M4.5 12.5l5 5L19.5 7"/>')
ICON_WARN = _svg('<path d="M12 4.2L3 19.6h18L12 4.2z"/><path d="M12 10v4"/><path d="M12 16.9v.1"/>')
ICON_CROSS = _svg('<path d="M6 6l12 12M18 6L6 18"/>')
ICON_PAW = _svg('<path d="M12 13.2c2.9 0 5.6 2.3 5.6 4.7 0 1.6-1.2 2.7-2.9 2.7-1 0-1.7-.4-2.7-.4s-1.7.4-2.7.4c-1.7 0-2.9-1.1-2.9-2.7 0-2.4 2.7-4.7 5.6-4.7z"/>'
                '<circle cx="4.9" cy="10.6" r="1.9"/><circle cx="8.3" cy="6.6" r="2"/>'
                '<circle cx="12.6" cy="5.4" r="2"/><circle cx="16.6" cy="7.2" r="1.9"/>'
                '<circle cx="19.3" cy="11.2" r="1.8"/>', filled=True)
ICON_CAMERA = _svg('<path d="M4 8h3l2-2.5h6L17 8h3a1 1 0 0 1 1 1v9a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V9a1 1 0 0 1 1-1z"/>'
                   '<circle cx="12" cy="13" r="3.4"/>')
ICON_PRINT = _svg('<path d="M7 8V3.5h10V8"/><rect x="4" y="8" width="16" height="8" rx="1.5"/>'
                  '<path d="M7 13h10v7.5H7z"/>')
ICON_CLIP = _svg('<rect x="5.5" y="4.5" width="13" height="16" rx="2"/><path d="M9 4.5a3 3 0 0 1 6 0"/>'
                 '<path d="M9 13.5l2.2 2.2L15.5 11"/>')
ICON_SCALE = _svg('<path d="M12 4v16M8 20h8"/><path d="M12 6.5L5.5 8 12 9.5 18.5 8 12 6.5z"/>'
                  '<path d="M5.5 8L3.4 13a3.4 3.4 0 0 0 4.2 0L5.5 8zM18.5 8l-2.1 5a3.4 3.4 0 0 0 4.2 0L18.5 8z"/>')


_V_ICONS = {"s": ICON_CHECK, "m": ICON_WARN, "t": ICON_CROSS}


def v_disc(v):
    return f'<span class="v-ico v-{v}">{_V_ICONS[v]}</span>'


def h_icon(svg, bad=False):
    return f'<span class="h-ico{" bad" if bad else ""}">{svg}</span>'


EMERGENCY = ("<div class=\"emergency\">" + h_icon(ICON_WARN, bad=True) +
             "<strong>Dog ate something toxic?</strong> Do not wait for symptoms. "
             "Call your vet, the ASPCA Poison Control line <strong>(888) 426-4435</strong> or the Pet Poison "
             "Helpline <strong>(855) 764-7661</strong> now.</div>")

VERDICTS = {
    "s": ("SAFE", v_disc("s"), "Safe for dogs in the stated portions"),
    "m": ("CAUTION", v_disc("m"), "Caution — small amounts only, or avoid (see below)"),
    "t": ("TOXIC", v_disc("t"), "Toxic — never feed"),
}
TITLE_SHORT = {"s": "Safe", "m": "Caution", "t": "Toxic — never feed"}


def fit_desc(base):
    """Pad a meta description into the 140-160 character window with honest
    clauses (never truncating mid-word). Bases are written short enough that
    one of the clauses always lands in-window."""
    if 140 <= len(base) <= 160:
        return base
    for extra in (" Free, no sign-up.", " Free checker, no sign-up.",
                  " Free checker — no sign-up, ever.", " Emergency steps included, free.",
                  " Symptoms and emergency steps included.",
                  " Checked against ASPCA, AKC, PetMD and VCA guidance.",
                  " Free — checked against ASPCA, AKC, PetMD and VCA guidance.",
                  " Free, no sign-up — checked against ASPCA, AKC, PetMD and VCA veterinary guidance."):
        cand = base + extra
        if 140 <= len(cand) <= 160:
            return cand
    return base


def food_title(f):
    t = f"Can Dogs Eat {f['n']}? — {TITLE_SHORT[f['v']]} | CanDogsEat"
    if len(t) <= 60:
        return t
    t = f"Can Dogs Eat {f['n']}? — {TITLE_SHORT[f['v']]}"
    if len(t) <= 60:
        return t
    return f"Can Dogs Eat {f['n']}? — {VERDICTS[f['v']][0].title()}"
CATEGORIES = [
    ("fruits", "Fruits"),
    ("vegetables", "Vegetables"),
    ("meats", "Meats & Seafood"),
    ("dairy", "Dairy & Eggs"),
    ("grains", "Grains & Bakery"),
    ("nuts", "Nuts & Seeds"),
    ("snacks", "Snacks & Sweets"),
    ("drinks", "Drinks"),
    ("pantry", "Pantry, Sauces & Spices"),
    ("meals", "Meals & Everyday Items"),
]
CAT_LABEL = dict(CATEGORIES)

ALIASES = {
    "scallions": "Green Onions", "spring onions": "Green Onions", "aubergine": "Eggplant",
    "courgette": "Zucchini", "crisps": "Potato Chips", "fries": "French Fries",
    "sweets": "Sugar-Free Candy", "xylitol": "Xylitol (Birch Sugar)", "birch sugar": "Xylitol (Birch Sugar)",
    "cola": "Soda & Cola", "coke": "Soda & Cola", "ground beef": "Beef", "mince": "Beef",
    "prawns": "Shrimp", "rocket": "Arugula", "coriander": "Cilantro (Coriander Leaf)",
    "garbanzo beans": "Chickpeas", "sultanas": "Raisins", "hotdogs": "Hot Dogs",
    "candy": "Sugar-Free Candy", "chips": "Potato Chips", "yoghurt": "Yogurt",
    "gum": "Chewing Gum", "eggs": "Eggs (Cooked)", "salmon": "Salmon (Cooked)",
    "bones": "Cooked Bones", "chicken bones": "Cooked Bones", "mushroom": "Mushrooms",
    "tomato": "Tomatoes", "potato": "Potatoes", "rice": "White Rice",
}

def slugify(name):
    s = name.lower().replace("&", "and")
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s

for f in FOODS:
    f["slug"] = slugify(f["n"])

POPULAR = ["Bananas", "Carrots", "Apples", "Peanut Butter", "Eggs (Cooked)", "Cheese", "Blueberries",
           "Watermelon", "Chicken", "Pumpkin", "Sweet Potatoes", "Strawberries", "Yogurt", "Popcorn",
           "Salmon (Cooked)", "Green Beans", "Cucumbers", "Broccoli", "Rice".replace("Rice", "White Rice"),
           "Honey", "Milk", "Tuna", "Pasta", "Bread"]
BY_NAME = {f["n"]: f for f in FOODS}

NAV = [("My dog ate…", "/my-dog-ate/"), ("Portion calculator", "/portion-calculator/"),
       ("Danger sweep", "/danger-sweep/"), ("Treat planner", "/treat-planner/"),
       ("Toxic foods", "/toxic-foods/"), ("A–Z list", "/a-z/"), ("Fruits", "/category/fruits/"),
       ("Vegetables", "/category/vegetables/"), ("Meats", "/category/meats/"), ("About", "/about/")]


def head(title, desc, path, ld_extra="", noindex=False):
    url = BASE + path
    ld = ('{"@context":"https://schema.org","@type":"WebSite","name":"CanDogsEat","url":"' + BASE + '/",'
          '"potentialAction":{"@type":"SearchAction","target":"' + BASE + '/?q={search_term_string}",'
          '"query-input":"required name=search_term_string"}}')
    robots = '<meta name="robots" content="noindex, follow">' if noindex else ''
    webpage_ld = "" if noindex else ('<script type="application/ld+json">' + json.dumps(
        {"@context": "https://schema.org", "@type": "WebPage", "name": title,
         "description": desc, "url": url, "inLanguage": "en", "dateModified": PAGE_MODIFIED_ISO,
         "isPartOf": {"@type": "WebSite", "name": "CanDogsEat", "url": BASE + "/"}}) + '</script>')
    canon = '' if noindex else f'<link rel="canonical" href="{url}">'
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
{robots}{canon}
<meta name="google-site-verification" content="4cG-Xgdo_r61ClE7yeh8MrbAPYSqcxFUXi9z2Y-alfo">
<meta name="msvalidate.01" content="1E87C6B7FD19545AFC1FB12AB9DDC39A">
<!-- GA4: property not yet created in Imad's Analytics account — add gtag here when the ID exists (chain owed). -->
<meta property="og:type" content="website">
<meta property="og:site_name" content="Can Dogs Eat">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="CanDogsEat — can dogs eat it? Safe, caution or toxic verdicts for 339 foods">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{BASE}/og-image.png">
<meta name="twitter:image:alt" content="CanDogsEat — can dogs eat it? Safe, caution or toxic verdicts for 339 foods">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" type="image/png" sizes="48x48" href="/favicon-48.png">
<link rel="icon" type="image/png" sizes="192x192" href="/icon-192.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="theme-color" content="#00E676">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Nunito:wght@700;800;900&family=Source+Sans+3:wght@400;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/css/style.css?v=unknown21">
<script type="application/ld+json">{ld}</script>
{webpage_ld}
{ld_extra}
</head>
<body>
<a class="skip-link" href="#main">Skip to main content</a>
<header class="site-header">
  <div class="header-in wrap">
    <a class="logo" href="/"><img class="logo-mark" src="/assets/logo.svg" alt="CanDogsEat logo" width="38" height="38">Can<span class="logo-accent">Dogs</span>Eat?</a>
    <nav class="main-nav">{''.join(f'<a href="{h}">{t}</a>' for t, h in NAV)}</nav>
  </div>
</header>
<main class="wrap" id="main" tabindex="-1">
"""


SISTERS = [
    ("CanIPackIt", "C", "#AD1457", "https://canipackit.pages.dev", "Can you pack this food? The traveller's checker for 16 destinations"),
    ("Playpocket", "P", "#FF1744", "https://playpocket.pages.dev", "200 free browser games — no downloads, no sign-ups"),
    ("WebMint", "W", "#25FB8E", "https://webmintpk.pages.dev", "All our free websites in one hub"),
]


def sisters():
    cards = "".join(
        f'<a class="sister-card" style="--sc:{c}" href="{u}">'
        f'<span class="sister-mark">{m}</span><span class="sister-body"><strong>{n}</strong>'
        f'<span>{d}</span></span><span class="sister-go">Open →</span></a>'
        for n, m, c, u, d in SISTERS)
    return f"""<section class="sisters">
  <h2>Related sites</h2>
  <div class="sister-grid">{cards}</div>
</section>
"""


# ------------------------------------------------------------ fleet directory
# Copied from the fleet directory spec (CanIPackIt build, 5 Dec 2026) + CanIPackIt itself.
DIRECTORY = [('Study & Scholarships',
  [('ScholarPath', 'https://web.scholarpath.workers.dev', 'Scholarships for Pakistani students'),
   ('Scholarship Deadline Wire', 'https://scholarship-deadline-wire.pages.dev', 'Verified scholarship deadlines, dated'),
   ('Meritwala', 'https://meritwala.pages.dev', 'MDCAT merit calculator'),
   ('GradeHisab', 'https://gradehisab.pages.dev', 'GPA & CGPA calculator'),
   ('Typing Test Hub', 'https://typingtesthub.pages.dev', 'Typing speed test & courses'),
   ('FundsProof', 'https://fundsproof.pages.dev', 'Proof-of-funds calculator for visas')]),
 ('Travel & Visas',
  [('ETA Atlas', 'https://eta-atlas.pages.dev', 'ETA, ESTA & ETIAS checker'),
   ('Arrival Atlas', 'https://arrival-atlas.pages.dev', 'Digital arrival forms guide'),
   ('Travel Rules Wire', 'https://travel-rules-wire.pages.dev', 'Travel rules, dated changes'),
   ('Descent Atlas', 'https://citizenship-atlas.pages.dev', 'Citizenship by descent checker'),
   ('Work-Abroad Finder', 'https://work-abroad-finder.pages.dev', 'Work abroad by passport & age'),
   ('UAE Fines Hub', 'https://uae-fines-hub.pages.dev', 'UAE fines & overstay costs'),
   ('Gulf Settlement Wire', 'https://gulf-settlement-wire.pages.dev', 'Gulf gratuity & settlement rights'),
   ('PaperChain', 'https://paperchain.pages.dev', 'Apostille & attestation chain builder'),
   ('Family Rights Atlas', 'https://family-rights-atlas.pages.dev', 'Spouse & dependant rights abroad'),
   ('CertRoute', 'https://certroute.pages.dev', 'Vaccine certificate checker'),
   ('CanIPackIt', 'https://canipackit.pages.dev', 'Can I pack this food? Border checker')]),
 ('Creator Tools',
  [('CreatorFlow', 'https://creatorsflow-ai.pages.dev', 'Free tools for YouTubers'),
   ('SubtitleFlow', 'https://subtitleflow-ai.pages.dev', 'Subtitle tools & converters'),
   ('Creator Money Wire', 'https://creator-money-wire.pages.dev', 'YouTube pay & policy news'),
   ('YT Earnings', 'https://yt-earnings.pages.dev', 'YouTube money calculator'),
   ('PriceMyDeal', 'https://pricemydeal.pages.dev', 'Brand-deal price calculator'),
   ('CutMint', 'https://cutmint.pages.dev', 'Auto video editor in your browser'),
   ('SoundMint', 'https://soundmint-b7t.pages.dev', 'Beat maker & voice studio'),
   ('ToonMint', 'https://toonmint.pages.dev', 'Cartoon & animation maker'),
   ('PhotoMint', 'https://photomint.pages.dev', 'Photo editor & ID photos'),
   ('GuestMint', 'https://guestmint.pages.dev', 'Record podcast guests remotely'),
   ('ClipMint', 'https://clipmint-580.pages.dev', 'Shorts clipping & captions service')]),
 ('Money & Pakistan Tools',
  [('PakCalc', 'https://pakcalc.pages.dev', 'Pakistan income tax calculator'),
   ('BijliHisab', 'https://bijlihisab.pages.dev', 'Electricity bill calculator'),
   ('PhoneHisab', 'https://phonehisab.pages.dev', 'Mobile PTA tax calculator')]),
 ('Everyday Tools',
  [('Data File Workbench', 'https://datafileworkbench.pages.dev', 'Convert & clean data files'),
   ('PDF Tools Hub', 'https://pdftoolshub.pages.dev', 'PDF tools in your browser'),
   ('Image Tools Hub', 'https://imagetoolshub-38j.pages.dev', 'Image tools in your browser'),
   ('Text Tools Hub', 'https://texttoolshub.pages.dev', 'Word counter & text tools'),
   ('DraftMint', 'https://draftmint.pages.dev', 'Writing tools & word finder'),
   ('Datemint', 'https://datemint.pages.dev', 'Age & date calculators'),
   ('Qraftly', 'https://qraftly.pages.dev', 'QR code maker'),
   ('PehchanPhoto', 'https://pehchanphoto.pages.dev', 'ID photo maker')]),
 ('Fun & Entertainment',
  [('Playpocket', 'https://playpocket.pages.dev', '200 free browser games'),
   ('Dreamland', 'https://dreamlandhd.pages.dev', 'Free legal movies & anime'),
   ('Dreamland Audio', 'https://dreamland-audio.pages.dev', 'Free audiobooks read aloud'),
   ('AniMint', 'https://animint.pages.dev', 'Anime charts, seasons & manga'),
   ('Anime Watch-Order Wire', 'https://anime-watch-order-wire.pages.dev', 'Anime watch orders & filler skips'),
   ('Whirlpop', 'https://whirlpop.pages.dev', 'Spin wheel & name picker'),
   ('PartyMint', 'https://partymint.pages.dev', 'Multiplayer party games on phones')]),
 ('Hub', [('WebMint', 'https://webmintpk.pages.dev', 'All our sites in one hub')])]


def directory():
    def esc(s):
        return s.replace("&", "&amp;")
    groups = ""
    for gname, entries in DIRECTORY:
        links = "".join(
            f'<li><a href="{u}"><strong>{esc(n)}</strong> — {esc(l)}</a></li>'
            for n, u, l in entries)
        groups += f'<div class="fleet-group"><h3>{esc(gname)}</h3><ul>{links}</ul></div>'
    return ('<section class="fleet-dir" id="all-our-websites">\n'
            '  <h2>All our websites</h2>\n'
            '  <p class="small">Every free tool and guide in the WebMint fleet — one family, no sign-ups.</p>\n'
            f'  <div class="fleet-grid">{groups}</div>\n'
            '</section>\n')


def foot(home=False):
    return f"""</main>
<div class="wrap">{sisters()}</div>
<footer class="site-footer">
  <div class="wrap">
  <p><strong>CanDogsEat</strong> — every verdict checked against ASPCA, AKC, PetMD and VCA guidance. Checked {CHECKED}.</p>
  <p class="foot-note">{DISCLAIMER}</p>
  <p class="foot-links"><a href="/about/">About &amp; sources</a> · <a href="/privacy/">Privacy</a> · <a href="/toxic-foods/">Toxic foods</a> · <a href="/a-z/">A–Z list</a> · <a href="/#all-our-websites">All our websites</a></p>
  </div>
</footer>
<script src="/assets/js/ads.js?v=unknown21" defer></script>
</body>
</html>
"""


def breadcrumb_ld(label, path, parent=None):
    items = [{"@type": "ListItem", "position": 1, "name": "CanDogsEat", "item": BASE + "/"}]
    if parent:
        items.append({"@type": "ListItem", "position": 2, "name": parent[0], "item": BASE + parent[1]})
    items.append({"@type": "ListItem", "position": len(items) + 1, "name": label, "item": BASE + path})
    data = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": items}
    return '<script type="application/ld+json">' + json.dumps(data) + '</script>'


# Ads (20 Dec 2026): one Native slot per page near the verdict/result.

def page(title, desc, path, body, ld_extra="", crumb_parent=None):
    # 20 Dec 2026: one Native slot per page near the verdict/result only —
    # no leader, no page-bottom slot, no popunder/social bar.
    if path != "/":
        ld_extra = ld_extra + breadcrumb_ld(title.split(" — ")[0].split(" | ")[0], path, crumb_parent)
    return head(title, desc, path, ld_extra) + body + (directory() if path == "/" else "") + foot(path == "/")


def itemlist_ld(name, foods):
    data = {"@context": "https://schema.org", "@type": "ItemList", "name": name,
            "numberOfItems": len(foods),
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": f"Can dogs eat {f['n'].lower()}?",
                                 "url": f"{BASE}/foods/{f['slug']}/"} for i, f in enumerate(foods)]}
    return '<script type="application/ld+json">' + json.dumps(data) + '</script>'


def chip(f):
    label, icon, _ = VERDICTS[f["v"]]
    return (f'<a class="food-chip v-{f["v"]}" href="/foods/{f["slug"]}/">'
            f'<span class="chip-icon">{icon}</span>{f["n"]}</a>')


def card(f):
    label, icon, _ = VERDICTS[f["v"]]
    return (f'<a class="card v-{f["v"]}" href="/foods/{f["slug"]}/">'
            f'<span class="card-verdict">{icon} {label}</span>'
            f'<span class="card-title">Can dogs eat {f["n"].lower()}?</span>'
            f'<span class="card-ex">{f["w"][:130]}{"…" if len(f["w"]) > 130 else ""}</span>'
            f'<span class="card-go">Full answer →</span></a>')


# ------------------------------------------------------------ food pages
SYMPTOMS_DEFAULT = {
    "s": "None expected in the amounts below. Too much of any people food can cause a mild, short-lived upset stomach (soft stool, gas).",
    "m": "In excess: vomiting, diarrhoea, gas and loss of appetite. Rich or fatty foods can trigger pancreatitis — repeated vomiting with a hunched, painful belly is the warning pattern.",
    "t": "Signs vary with the amount eaten — vomiting, diarrhoea, lethargy and loss of appetite are common first signs.",
}
ACTION_DEFAULT = {
    "s": "No action needed. Keep all treats and people food under about 10% of your dog's daily calories.",
    "m": "A small amount eaten: offer water and monitor for 24 hours. Call your vet if vomiting or diarrhoea persists, your dog is very young, old or small, or a large amount was eaten.",
    "t": "Call your vet or a poison line now — ASPCA Poison Control (888) 426-4435 or Pet Poison Helpline (855) 764-7661. Do not induce vomiting unless a vet tells you to.",
}


# ------------------------------------------------------------ tool data helpers
# The checker and the portion calculator reuse ONLY the per-food data above:
# symptoms/action resolve exactly as the food pages resolve them (explicit
# field, else the per-verdict default already used on the pages), and portions
# are quoted verbatim from each food's existing "how much" text (f["a"]).
_SIZE_RE = re.compile(r"for an?\s+(small|medium|large)(?:\s+or\s+(small|medium|large))?\s+dog", re.I)
_SKIP_RE = re.compile(r"\b(Small|Medium|Large) dogs?: skip", re.I)


def resolved_symptoms(f):
    return f.get("s", SYMPTOMS_DEFAULT[f["v"]])


def resolved_action(f):
    return f.get("d", ACTION_DEFAULT[f["v"]])


def extract_portions(f):
    """Per-size portion phrases quoted from f['a']; {} when the food's data
    carries no per-size portion guidance (the calculator then says so)."""
    if f["v"] == "t":
        return {}
    a = f["a"]
    out = {}
    prev = 0
    for m in _SIZE_RE.finditer(a):
        seg = a[prev:m.start()]
        cut = max(seg.rfind(". "), seg.rfind("; "))
        if cut != -1:
            seg = seg[cut + 2:]
        seg = seg.strip(" ,;")
        if seg.startswith("(") and ")" not in seg:
            seg = seg[1:]
        for g in (m.group(1), m.group(2)):
            if g:
                out[g.lower()] = seg
        prev = m.end()
    for m in _SKIP_RE.finditer(a):
        out.setdefault(m.group(1).lower(), "skip")
    if "any size dog" in a:
        seg = a.split(", any size dog")[0]
        cut = max(seg.rfind(". "), seg.rfind("; "))
        if cut != -1:
            seg = seg[cut + 2:]
        for s in ("small", "medium", "large"):
            out.setdefault(s, seg.strip(" ,;"))
    return out


def faq_for(f):
    label, icon, short = VERDICTS[f["v"]]
    q1 = f"Can dogs eat {f['n'].lower()}?"
    a1 = f"{short}. {f['w']}"
    q2 = f"My dog ate {f['n'].lower()} — what should I do?"
    a2 = f.get("s", SYMPTOMS_DEFAULT[f["v"]]) + " " + f.get("d", ACTION_DEFAULT[f["v"]])
    q3 = f"How much {f['n'].lower()} can a dog eat?"
    a3 = f["a"]
    q4 = (f"How do I keep {f['n'].lower()} away from my dog?" if f["v"] == "t"
          else f"How should I prepare {f['n'].lower()} for my dog?")
    return [(q1, a1), (q2, a2), (q3, a3), (q4, f["p"])]


def food_page(f):
    label, icon, short = VERDICTS[f["v"]]
    path = f"/foods/{f['slug']}/"
    faqs = faq_for(f)
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage",
              "mainEntity": [{"@type": "Question", "name": q,
                              "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}
    ld = '<script type="application/ld+json">' + json.dumps(faq_ld) + '</script>'
    faq_html = "".join(f"<h3>{q}</h3><p>{a}</p>" for q, a in faqs)
    cat_items = [g for g in FOODS if g["c"] == f["c"]]
    idx = cat_items.index(f)
    related = [cat_items[(idx + i) % len(cat_items)] for i in range(1, 7)]
    rel_html = "".join(card(g) for g in related)
    emergency = EMERGENCY if f["v"] == "t" else ""
    body = f"""
<section class="hero">
  <p class="kicker">{CAT_LABEL[f['c']]} · checked {CHECKED}</p>
  <h1>Can dogs eat {f['n'].lower()}?</h1>
  <div class="big-verdict v-{f['v']}"><span class="bv-icon">{icon}</span><span><span class="bv-label">{label}</span><span class="bv-short">{short}</span></span></div>
  {emergency}
  {'' if f['v'] == 't' else '<div class="closest-note"><strong>Plain food only:</strong> this verdict is for plain ' + f['n'].lower() + ' as described below. If it was cooked or mixed with xylitol, chocolate, grapes or raisins, onion or garlic (including powders), macadamia nuts, alcohol or caffeine, treat it as toxic / unknown and call your vet or a poison line now.</div>'}
  <p><button type="button" class="share-card-btn" data-card-slug="{f['slug']}">{ICON_CAMERA} Save this verdict as a shareable image card</button> <span class="small">Drawn on your device from this page's own verdict — send it to family or post it.</span></p>
</section>
<section>
  <h2>{'Is ' + f['n'].lower() + ' toxic to dogs?' if f['v'] == 't' else 'Is ' + f['n'].lower() + ' safe for dogs?'}</h2>
  <p>{f['w']}</p>
  <div class="ad-slot" data-slot="native"></div>
  <h2>How much {f['n'].lower()} can a dog eat?</h2>
  <p>{f['a']}</p>
  {'' if f['v'] == 't' else '<p class="small">Not sure what that means for your dog\'s size? Use the <a href="/portion-calculator/">dog portion calculator by weight</a>.</p>'}
  <h2>{'How to keep ' + f['n'].lower() + ' away from your dog' if f['v'] == 't' else 'How to prepare ' + f['n'].lower() + ' for a dog'}</h2>
  <p>{f['p']}</p>
  <h2>My dog ate {f['n'].lower()} — what to do now</h2>
  <p><strong>Symptoms to watch for:</strong> {f.get('s', SYMPTOMS_DEFAULT[f['v']])}</p>
  <p><strong>What to do now:</strong> {f.get('d', ACTION_DEFAULT[f['v']])}</p>
  <p class="small">Ate something else too? Run it through the <a href="/my-dog-ate/">“my dog ate something” checker</a> for the same verdict, symptoms and next steps in one screen.</p>
  <div class="note-box"><p class="small">{DISCLAIMER}</p>
  <p class="small">Sources: <a href="https://www.aspca.org/pet-care/aspca-poison-control/people-foods-avoid-feeding-your-pets?utm" rel="noopener">ASPCA Animal Poison Control — people foods to avoid</a> · <a href="https://www.petpoisonhelpline.com/" rel="noopener">Pet Poison Helpline</a> · Merck Veterinary Manual, AKC, PetMD and VCA guidance. Verdicts checked {CHECKED}; core toxic list rechecked 20 December 2026. <a href="/about/">How verdicts are decided</a>.</p></div>
  <h2>Questions people ask</h2>
  {faq_html}
  <h2>More {CAT_LABEL[f['c']].lower()} — can dogs eat them?</h2>
  <div class="cards">{rel_html}</div>
  <p><a href="/category/{f['c']}/">All {CAT_LABEL[f['c']].lower()} →</a> · <a href="/a-z/">Full A–Z list →</a></p>
</section>
<script src="/assets/js/features.js?v=unknown21" defer></script>"""
    title = food_title(f)
    desc = fit_desc(f"Can dogs eat {f['n'].lower()}? {short}. Why, the portion, preparation, and what to do if your dog ate it.")
    if len(desc) > 160:
        desc = fit_desc(f"Can dogs eat {f['n'].lower()}? {TITLE_SHORT[f['v']]}. Why, portion, preparation and emergency steps.")
    return path, page(title, desc, path, body, ld, crumb_parent=(CAT_LABEL[f["c"]], f"/category/{f['c']}/"))


# ------------------------------------------------------------ tools (checker + calculator)
def checker_html(native=True):
    return f"""
<section class="tool-box checker-box" id="ate-checker">
  <h2>{h_icon(ICON_WARN, bad=True)}My dog ate something — get the action plan</h2>
  <p class="lede">Pick the food and get one screen: the verdict, the symptoms to watch for, and exactly what to do now. Not listed? The verdict is <strong>UNKNOWN</strong> — unknown never means safe, so call your vet or a poison line. Free — no sign-up, nothing to install.</p>
  <label for="ate-search"><strong>What did your dog eat?</strong></label>
  <input id="ate-search" type="search" placeholder="Start typing: chocolate, grapes, bananas…" autocomplete="off">
  <div id="ate-results" aria-live="polite"></div>
  <div id="ate-plan" aria-live="polite"></div>
</section>
{'<div class="ad-slot" data-slot="native"></div>' if native else ''}"""


def calculator_html(native=True):
    return f"""
<section class="tool-box calc-box" id="portion-calculator">
  <h2>{h_icon(ICON_SCALE)}Portion calculator — how much can my dog have?</h2>
  <p class="lede">Enter your dog's weight and pick a safe or caution food. The suggested portion is quoted from that food's own published portion guidance — never a made-up number. An unlisted food is <strong>UNKNOWN</strong> — unknown never means safe, so it gets no portion. Free — no sign-up.</p>
  <label for="calc-search"><strong>Food</strong></label>
  <input id="calc-search" type="search" placeholder="Start typing: bananas, cheese, carrots…" autocomplete="off">
  <div id="calc-results" aria-live="polite"></div>
  <p id="calc-food-name" class="calc-chosen"></p>
  <label for="calc-weight"><strong>Your dog's weight</strong></label>
  <div class="calc-row">
    <input id="calc-weight" type="number" min="0.5" max="120" step="0.1" placeholder="e.g. 8">
    <select id="calc-unit" aria-label="Weight unit"><option value="kg">kg</option><option value="lb">lb</option></select>
    <button type="button" id="calc-go">Get portion</button>
  </div>
  <p class="small">Size bands only pick which of the food's published portions applies: small = under 10 kg · medium = 10–25 kg · large = over 25 kg. Where a food's guidance has no per-size portion, the calculator says so instead of inventing one.</p>
  <div id="calc-plan" aria-live="polite"></div>
</section>
{'<div class="ad-slot" data-slot="native"></div>' if native else ''}"""


def checker_page():
    body = f"""
<section class="hero">
  <p class="kicker">Emergency checker</p>
  <h1>My dog ate something — <span>what do I do now?</span></h1>
  <p class="lede">One screen per food: the verdict, the symptoms to watch for, and the next steps — drawn from the same ASPCA, AKC, PetMD and VCA-checked data as every food page on this site, for all {len(FOODS)} foods. Free, no sign-up.</p>
</section>
{EMERGENCY}
{checker_html()}
<section>
  <div class="note-box"><p class="small">{DISCLAIMER}</p></div>
  <p>Prefer to browse? See the <a href="/toxic-foods/">full toxic foods list</a>, the <a href="/a-z/">A–Z list</a>, or work out a safe portion with the <a href="/portion-calculator/">portion calculator</a>. Chocolate specifically? See <a href="/my-dog-ate-chocolate/">my dog ate chocolate — dose by weight</a>.</p>
</section>
<script src="/assets/js/tools.js?v=unknown21" defer></script>
<script src="/assets/js/features.js?v=unknown21" defer></script>"""
    return "/my-dog-ate/", page("My Dog Ate Something — Checker & Action Plan | CanDogsEat",
                                 fit_desc(f"Dog ate something? Pick the food and get the verdict, symptoms to watch for and what to do now, for all {len(FOODS)} foods."),
                                 "/my-dog-ate/", body)


def calculator_page():
    body = f"""
<section class="hero">
  <p class="kicker">Portion calculator</p>
  <h1>How much of that can <span>my dog</span> have?</h1>
  <p class="lede">Enter your dog's weight, pick a food, and get the portion range published for a dog that size — quoted from the food's own checked guidance. If a food has no per-size portion in its guidance, the calculator tells you that honestly. Free, no sign-up.</p>
</section>
{calculator_html()}
<section>
  <div class="note-box"><p class="small">{DISCLAIMER}</p></div>
  <p>Dog already ate it? Use the <a href="/my-dog-ate/">“my dog ate something” checker</a> for symptoms and next steps. Planning a week of treats instead? The <a href="/treat-planner/">treat planner</a> builds a 7-day rotation from safe foods only, with these same published portions.</p>
</section>"""
    return "/portion-calculator/", page("Dog Portion Calculator by Weight | CanDogsEat",
                                         fit_desc("Portion calculator for dogs: enter your dog's weight and get the published portion for safe and caution foods, quoted from the checked guidance."),
                                         "/portion-calculator/", body)


# ------------------------------------------------------------ danger sweep + treat planner (Beyond-Winners, 7 Dec 2026)
# Both run ONLY on the existing per-food data: the sweep lists exactly the
# toxic set with each food's published what-to-do note; the planner offers
# SAFE foods only, with portions quoted verbatim from extract_portions().
def sweep_page():
    toxics = [f for f in FOODS if f["v"] == "t"]
    groups = ""
    for slug, label in CATEGORIES:
        items = sorted([f for f in toxics if f["c"] == slug], key=lambda x: x["n"])
        if not items:
            continue
        lis = "".join(
            f'<li class="sweep-item"><label><input type="checkbox" class="sweep-tick" data-slug="{f["slug"]}"> '
            f'<strong>{v_disc("t")} {f["n"]}</strong></label> <span class="sweep-act">{resolved_action(f)}</span> '
            f'<a href="/foods/{f["slug"]}/">Full page →</a></li>'
            for f in items)
        groups += f'<h2>{label}</h2><ul class="sweep-group">{lis}</ul>'
    body = f"""
<section class="hero">
  <p class="kicker">Household danger sweep</p>
  <h1>Walk your home, <span>tick what's in it</span></h1>
  <p class="lede">All {len(toxics)} foods on this site's toxic list, grouped by where they live in your home. Tick each one you actually have — every food carries its published what-to-do note — and finish with a printable fridge card of your own danger list. Ticks are saved on this device only (in your browser's local storage) — nothing is uploaded, there is no account.</p>
</section>
{EMERGENCY}
<section id="sweep-list">
  <p id="sweep-progress" class="calc-chosen" aria-live="polite"></p>
  {groups}
</section>
<section id="fridge-card" class="fridge-card">
  <h2>{h_icon(ICON_WARN, bad=True)}Your fridge card — toxic foods found in your home</h2>
  <p id="fridge-empty">Nothing ticked yet. Work through the list above and tick the toxic foods your home actually has — they will appear here with what to do if your dog gets into them.</p>
  <ul id="fridge-list"></ul>
  <p class="small">Keep this on the fridge so everyone in the house knows. If your dog eats any of these: ASPCA Poison Control (888) 426-4435 · Pet Poison Helpline (855) 764-7661. Saved on this device only.</p>
  <p><button type="button" id="fridge-print" class="share-card-btn">{ICON_PRINT} Print this fridge card</button></p>
</section>
<section>
  <div class="note-box"><p class="small">{DISCLAIMER}</p></div>
  <p>See also the <a href="/toxic-foods/">full toxic foods list</a> and the <a href="/my-dog-ate/">“my dog ate something” checker</a>.</p>
</section>
<style>
@media print {{
  body * {{ visibility: hidden; }}
  #fridge-card, #fridge-card * {{ visibility: visible; }}
  #fridge-card {{ position: absolute; left: 0; top: 0; width: 100%; border: none; }}
  #fridge-print {{ display: none; }}
}}
</style>
<script src="/assets/js/features.js?v=unknown21" defer></script>"""
    return "/danger-sweep/", page("Danger Sweep — Toxic Foods Checklist | CanDogsEat",
                                  fit_desc(f"Tick off the {len(toxics)} foods toxic to dogs that are actually in your home, and print a fridge card with what to do if your dog eats each one."),
                                  "/danger-sweep/", body)


def planner_page():
    safe = [f for f in FOODS if f["v"] == "s"]
    with_por = [f for f in safe if extract_portions(f)]
    body = f"""
<section class="hero">
  <p class="kicker">Treat planner</p>
  <h1>A week of treats, <span>from safe foods only</span></h1>
  <p class="lede">Pick your dog's size, tick the safe foods you have, and get a 7-day rotation. Every portion is quoted word-for-word from that food's own published portion guidance — nothing is calculated or invented here. Your plan is saved on this device only (in your browser's local storage) — nothing is uploaded, there is no account.</p>
</section>
<section class="tool-box planner-box" id="treat-planner">
  <h2>{h_icon(ICON_PAW)}Build the week</h2>
  <label for="planner-size"><strong>Your dog's size</strong></label>
  <select id="planner-size">
    <option value="small">Small — under 10 kg</option>
    <option value="medium">Medium — 10–25 kg</option>
    <option value="large" selected>Large — over 25 kg</option>
  </select>
  <p id="planner-note" class="small" aria-live="polite"></p>
  <div id="planner-foods" class="planner-foods"></div>
  <p><button type="button" id="planner-build" class="share-card-btn">Build my 7-day rotation</button>
  <button type="button" id="planner-clear" class="btn-secondary">Clear saved plan</button></p>
  <div id="planner-plan" aria-live="polite"></div>
</section>
<section>
  <h2>The honest limits</h2>
  <p>Of the {len(safe)} foods this site marks {v_disc("s")} safe, {len(with_por)} publish a per-size portion and appear in the planner (for the sizes their guidance covers). The other {len(safe) - len(with_por)} safe foods publish no per-size portion, so they are left out rather than given a guessed amount — exactly how the <a href="/portion-calculator/">portion calculator</a> handles them. {v_disc("m")} caution and {v_disc("t")} toxic foods are never offered as treats.</p>
  <div class="note-box"><p class="small">{DISCLAIMER}</p></div>
</section>
<script src="/assets/js/features.js?v=unknown21" defer></script>"""
    return "/treat-planner/", page("Dog Treat Planner — Safe Foods Only | CanDogsEat",
                                   fit_desc("Build a 7-day treat rotation for your dog from safe foods only, with portions quoted verbatim from the checked guidance. Saved on your device only."),
                                   "/treat-planner/", body)


# ------------------------------------------------------------ homepage
HOME_FAQS = [
    ("What foods are toxic to dogs?",
     "The dangerous core list: chocolate, grapes and raisins (and currants), xylitol (birch sugar) in sugar-free products, onions, garlic, chives and leeks in every form, macadamia nuts, alcohol, coffee and caffeine, raw yeast dough, avocado, cooked bones and nutmeg. See the full <a href=\"/toxic-foods/\">toxic foods page</a> — every toxic food with the reason for each."),
    ("Can dogs eat bananas?",
     "Yes — bananas are safe and nutritious in slices. See the <a href=\"/foods/bananas/\">banana page</a> for portions by dog size."),
    ("My dog just ate something — what do I do first?",
     "Stay calm and identify what and roughly how much was eaten. If it is on the toxic list (chocolate, grapes, xylitol, onion family, macadamia, alcohol, cooked bones), call your vet or the ASPCA Poison Control line (888) 426-4435 immediately — early treatment changes outcomes. Do not make your dog vomit unless a vet instructs it."),
    ("How much people food can a dog have?",
     "The vet rule of thumb: treats and people food together should stay under about 10% of a dog's daily calories, and the other 90% should be a complete dog food. Every page on this site gives portions inside that rule."),
    ("What if a food is not on this site?",
     "Then its verdict is UNKNOWN — and unknown never means safe. Do not feed an unlisted food until your vet confirms it is safe for your dog. If your dog already ate it, call your vet, ASPCA Poison Control (888) 426-4435 or Pet Poison Helpline (855) 764-7661, keep the packaging or ingredient list, and note how much was eaten, when, and your dog's weight."),
    ("Are these verdicts veterinary advice?",
     "No. They are a plain-English summary of published guidance from the ASPCA, Pet Poison Helpline, Merck Veterinary Manual, AKC, PetMD and VCA, checked on " + CHECKED + ". Your own vet — who knows your dog — always has the final word."),
]


def homepage():
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage",
              "mainEntity": [{"@type": "Question", "name": q,
                              "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}} for q, a in HOME_FAQS]}
    ld = '<script type="application/ld+json">' + json.dumps(faq_ld) + '</script>'
    toxics = [f for f in FOODS if f["v"] == "t"]
    famous = [BY_NAME[n] for n in ["Chocolate", "Grapes", "Raisins", "Xylitol (Birch Sugar)", "Onions", "Garlic",
                                   "Macadamia Nuts", "Avocado", "Cooked Bones", "Coffee", "Alcohol".replace("Alcohol", "Beer"), "Raw Bread Dough"]]
    toxic_chips = "".join(chip(f) for f in famous)
    pop_cards = "".join(card(BY_NAME[n]) for n in POPULAR if n in BY_NAME)
    cat_cards = ""
    for slug, label in CATEGORIES:
        n = sum(1 for f in FOODS if f["c"] == slug)
        nt = sum(1 for f in FOODS if f["c"] == slug and f["v"] == "t")
        cat_cards += (f'<a class="card" href="/category/{slug}/"><span class="card-title">{label}</span>'
                      f'<span class="card-ex">{n} foods checked' + (f' · {nt} toxic' if nt else '') + '</span>'
                      f'<span class="card-go">Browse →</span></a>')
    faq_html = "".join(f"<h3>{q}</h3><p>{a}</p>" for q, a in HOME_FAQS)
    hero_food = BY_NAME["Chocolate"]
    hlabel, hicon, hshort = VERDICTS[hero_food["v"]]
    n_safe = sum(1 for f in FOODS if f["v"] == "s")
    body = f"""
<section class="hero hero-home">
  <p class="eyebrow">Instant food checker · Free · No sign-up</p>
  <h1>Can dogs eat that?</h1>
  <p class="lede">One clear answer for {len(FOODS)} human foods — <strong>safe</strong>, <strong>caution</strong>, or <strong>toxic</strong> — with the reason, the right portion, and what to do if your dog already ate it.</p>
  <div class="hero-grid">
    <div class="search-box">
      <label for="food-search">Type a food — get the verdict instantly</label>
      <input id="food-search" type="search" placeholder="Try: bananas, chocolate, peanut butter…" autocomplete="off">
      <div id="search-results" aria-live="polite"></div>
      <p class="unknown-rule">Not in the list? That verdict is <strong>UNKNOWN</strong> — and unknown never means safe. Do not feed an unlisted food until your vet confirms it, and if your dog already ate it, call your vet or a poison line now.</p>
    </div>
    <div class="hero-panel">
      <p class="hp-label">A real verdict, straight from the database</p>
      <p class="hp-q">Can dogs eat {hero_food['n'].lower()}?</p>
      <div class="hp-verdict v-{hero_food['v']}">{hicon}<span><span class="hp-vlabel">{hlabel}</span><span class="hp-vshort">{hshort}</span></span></div>
      <p class="hp-why">{hero_food['w'][:170]}…</p>
      <div class="hp-meta"><span><strong>Safe portion:</strong> none — never feed</span><a href="/foods/{hero_food['slug']}/">Full answer →</a></div>
    </div>
  </div>
  <div class="proof-row">
    <div class="stat"><span class="stat-n">{len(FOODS)}</span><span class="stat-l">human foods checked, one page each</span></div>
    <div class="stat"><span class="stat-n">{len(toxics)}</span><span class="stat-l">toxic foods listed with emergency steps</span></div>
    <div class="stat"><span class="stat-n">{n_safe}</span><span class="stat-l">safe foods with portions by dog size</span></div>
  </div>
  <p class="proof-src">Every verdict checked against <strong>ASPCA</strong> Animal Poison Control, the <strong>AKC</strong>, <strong>PetMD</strong> and <strong>VCA</strong> veterinary guidance — checked {CHECKED}.</p>
</section>
<section class="band">
  <p class="eyebrow">Emergency checker</p>
{checker_html()}
{EMERGENCY}
</section>
<section class="band tint bleed">
  <p class="eyebrow">Keep away</p>
  <h2>{h_icon(ICON_WARN, bad=True)}The toxic shelf — never feed these</h2>
  <p>These are the foods that send dogs to emergency vets. Tap any one for the full danger profile and what to do if it has already been eaten.</p>
  <div class="chips">{toxic_chips}</div>
  <p><a href="/toxic-foods/">See all {len(toxics)} toxic foods →</a> · <a href="/danger-sweep/">Do the household danger sweep — tick off what's in your home and print a fridge card →</a></p>
</section>
<section class="band">
  <p class="eyebrow">Most checked</p>
  <h2>Can dogs eat…? Most asked foods</h2>
  <div class="cards">{pop_cards}</div>
</section>
<section class="band tint bleed">
  <p class="eyebrow">Portions</p>
{calculator_html(native=False)}
</section>
<section class="band">
  <p class="eyebrow">Browse</p>
  <h2>Browse by category</h2>
  <div class="cards">{cat_cards}</div>
</section>
<section class="band tint bleed">
  <p class="eyebrow">The method</p>
  <h2>How this site works</h2>
  <p>Magazine articles bury the answer under a life story. This site is a database instead: one page per food, the verdict as the first thing on the page, then the veterinary reasoning, a portion sized for small and large dogs, preparation rules, and an “already eaten it?” section with symptoms and next steps. Sources and method are on the <a href="/about/">About page</a>.</p>
</section>
<section class="band">
  <p class="eyebrow">Answers</p>
  <h2>Questions people ask</h2>
  {faq_html}
  <div class="note-box"><p class="small">{DISCLAIMER}</p></div>
</section>
<section class="closing deep bleed">
  <p class="eyebrow">Before the next bite</p>
  <h2>One clear answer, before your dog eats it.</h2>
  <p>Check the food first — it takes seconds, and the answer comes with the portion, the preparation rules and the emergency steps.</p>
  <p><a class="btn btn-white" href="/my-dog-ate/">My dog ate something — check it now</a></p>
  <p class="fine">CanDogsEat is general information drawn from published veterinary guidance — it is not veterinary advice and does not replace your own vet. Dog ate something toxic? Do not wait for symptoms: call your vet, ASPCA Poison Control (888) 426-4435 or the Pet Poison Helpline (855) 764-7661 now.</p>
</section>
<script src="/assets/js/search.js?v=unknown21" defer></script>
<script src="/assets/js/tools.js?v=unknown21" defer></script>
<script src="/assets/js/features.js?v=unknown21" defer></script>
<!--ENHANCE12_TIER2B--><style>.qa10{{max-width:860px;margin:2.5rem auto;padding:1.4rem 1.2rem;border:1px solid rgba(127,127,127,.35);border-radius:16px;box-sizing:border-box}}.qa10 *{{box-sizing:border-box}}.qa10 h2{{margin-top:0}}.qa10 h3{{margin:1.1rem 0 .3rem}}.qa10 p,.qa10 li{{line-height:1.65}}.qa10 .tbl{{overflow-x:auto}}.qa10 table{{border-collapse:collapse;width:100%}}.qa10 th,.qa10 td{{border:1px solid rgba(127,127,127,.35);padding:.5rem;text-align:left}}.qa10 .links{{display:flex;flex-wrap:wrap;gap:.6rem;margin-top:1rem}}.qa10 .links a{{border:1px solid currentColor;border-radius:999px;padding:.35rem .8rem;text-decoration:none}}.qa10 .trust{{font-weight:600;margin-top:1rem}}</style><section class="qa10" aria-label="Answer in 10 seconds"><h2>Answer in 10 seconds</h2><h3>What human foods are safe for dogs?</h3><p>Plain carrots, blueberries, cooked eggs, plain rice, boneless cooked chicken, green beans, pumpkin and apple slices without seeds are generally safe in small portions for most dogs.</p><h3>Can dogs eat grapes or raisins?</h3><p>No. Grapes and raisins can cause kidney failure and no safe amount is known. If your dog ate any, call a vet immediately.</p><h3>Can dogs eat chocolate?</h3><p>No. Chocolate contains theobromine, which dogs cannot process safely. Darker chocolate is more dangerous. Call a vet if any was eaten.</p><div class="links"><a href="/safe-human-foods-for-dogs/">Safe foods list for dogs</a><a href="/my-dog-ate/">My dog ate… — act now</a><a href="/my-dog-ate-chocolate/">My dog ate chocolate — dose by weight</a><a href="/toxic-foods/">Toxic foods list</a><a href="/portion-calculator/">Portion calculator</a><a href="/a-z/">All 339 foods A–Z</a></div></section><script type="application/ld+json">{{"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{{"@type": "Question", "name": "What human foods are safe for dogs?", "acceptedAnswer": {{"@type": "Answer", "text": "Plain carrots, blueberries, cooked eggs, plain rice, boneless cooked chicken, green beans, pumpkin and apple slices without seeds are generally safe in small portions for most dogs."}}}}, {{"@type": "Question", "name": "Can dogs eat grapes or raisins?", "acceptedAnswer": {{"@type": "Answer", "text": "No. Grapes and raisins can cause kidney failure and no safe amount is known. If your dog ate any, call a vet immediately."}}}}, {{"@type": "Question", "name": "Can dogs eat chocolate?", "acceptedAnswer": {{"@type": "Answer", "text": "No. Chocolate contains theobromine, which dogs cannot process safely. Darker chocolate is more dangerous. Call a vet if any was eaten."}}}}]}}</script>"""
    return page(f"Can Dogs Eat? {len(FOODS)} Foods: Safe, Caution or Toxic",
                fit_desc(f"Can dogs eat it? Instant verdicts for {len(FOODS)} foods — safe, caution or toxic — with portions, preparation and emergency steps."),
                "/", body, ld)


def category_page(slug, label):
    items = [f for f in FOODS if f["c"] == slug]
    cards = "".join(card(f) for f in sorted(items, key=lambda x: x["n"]))
    nt = sum(1 for f in items if f["v"] == "t")
    body = f"""
<section class="hero">
  <p class="kicker">Category</p>
  <h1>Can dogs eat… <span>{label.lower()}</span></h1>
  <p class="lede">{len(items)} {label.lower()} checked — {v_disc("s")} safe, {v_disc("m")} caution, {v_disc("t")} toxic ({nt} toxic in this category). Tap any food for the full answer.</p>
</section>
<section><div class="cards">{cards}</div>
<div class="note-box"><p class="small">{DISCLAIMER}</p></div></section>"""
    return f"/category/{slug}/", page(f"Can Dogs Eat {label}? | CanDogsEat",
                                       fit_desc(f"Can dogs eat {label.lower()}? {len(items)} foods checked — safe, caution or toxic — with portions, preparation and emergency steps for each."),
                                       f"/category/{slug}/", body,
                                       itemlist_ld(f"Can dogs eat {label.lower()}? {len(items)} foods checked",
                                                   sorted(items, key=lambda x: x["n"])))


def az_page():
    from collections import defaultdict
    groups = defaultdict(list)
    for f in sorted(FOODS, key=lambda x: x["n"]):
        groups[f["n"][0].upper()].append(f)
    parts = ""
    for letter in sorted(groups):
        parts += f"<h2>{letter}</h2><div class=\"chips\">" + "".join(chip(f) for f in groups[letter]) + "</div>"
    body = f"""
<section class="hero">
  <p class="kicker">Full index</p>
  <h1>Every food, <span>A–Z</span></h1>
  <p class="lede">All {len(FOODS)} foods checked on CanDogsEat, in alphabetical order. {v_disc("s")} safe · {v_disc("m")} caution · {v_disc("t")} toxic. A food that is not listed here is <strong>UNKNOWN</strong> — unknown never means safe; check with your vet before feeding it.</p>
</section>
<section class="az-list">{parts}
<div class="note-box"><p class="small">{DISCLAIMER}</p></div></section>"""
    return "/a-z/", page(f"Can Dogs Eat…? A–Z List of {len(FOODS)} Foods | CanDogsEat",
                          fit_desc(f"The complete A–Z index of {len(FOODS)} foods dogs can or cannot eat, with one-glance safe, caution and toxic verdicts for every food."),
                          "/a-z/", body)


def toxic_page():
    toxics = sorted([f for f in FOODS if f["v"] == "t"], key=lambda x: x["n"])
    rows = "".join(
        f'<tr><td><a href="/foods/{f["slug"]}/"><strong>{f["n"]}</strong></a></td><td>{f["w"][:170]}{"…" if len(f["w"]) > 170 else ""}</td></tr>'
        for f in toxics)
    body = f"""
<section class="hero">
  <p class="kicker">Keep away</p>
  <h1>Toxic foods for dogs — <span>the full list</span></h1>
  <p class="lede">{len(toxics)} foods that are toxic or dangerous enough to never feed, each cross-checked against ASPCA Poison Control, AKC, PetMD and VCA guidance.</p>
</section>
{EMERGENCY}
<section>
<h2>Severity: who to call, and how fast</h2>
<p><strong>Call a vet or poison line now, any amount, even if your dog looks fine:</strong> xylitol (birch sugar), grapes, raisins and currants, chocolate and cocoa, coffee and caffeine, onions, garlic, chives and leeks in any form (powders included), macadamia nuts, alcohol, and raw yeast dough. Signs can be delayed — xylitol within the hour, chocolate in 6–12 hours, grape kidney injury over 1–3 days, onion-family anaemia over several days — so never wait for symptoms with these.</p>
<p>Every other food on this list is also <strong>never feed</strong>: call your vet or a poison line for advice the same day if it was eaten, and immediately if the amount was large, your dog is small, young, old or unwell, or you see vomiting, weakness, tremors, pale gums, dark urine or breathing trouble. Do not make your dog vomit unless a vet tells you to. A food that is <strong>not on any list here is UNKNOWN, not safe</strong> — check with your vet before feeding it.</p>
<table class="data"><tr><th>Food</th><th>Why it is dangerous</th></tr>{rows}</table>
<div class="ad-slot" data-slot="native"></div>
<h2>Check your own home</h2>
<p>Work through the <a href="/danger-sweep/"><strong>household danger sweep</strong></a> — the same {len(toxics)} toxic foods as a tick-off checklist, ending in a printable fridge card of the ones actually in your home.</p>
<p>For the other side of the shelf, see <a href="/safe-human-foods-for-dogs/">what human foods are safe for dogs</a> — the full safe list with portions.</p>
<h2>The five that poison the most dogs</h2>
<p><strong>Chocolate</strong> (theobromine — dose depends on type and the dog's size), <strong>xylitol</strong> in sugar-free products (blood sugar crash within the hour), <strong>grapes and raisins</strong> (kidney failure, no safe dose), the <strong>onion family</strong> (red-blood-cell damage that appears days later), and <strong>cooked bones</strong> (splinters that perforate guts). Every one has a full page above.</p>
<div class="note-box"><p class="small">{DISCLAIMER}</p></div>
</section>"""
    return "/toxic-foods/", page(f"Toxic Foods for Dogs — Full List ({len(toxics)}) | CanDogsEat",
                                  fit_desc(f"{len(toxics)} foods toxic to dogs, with the reason for each, symptoms to watch for and the exact emergency steps to take."),
                                  "/toxic-foods/", body,
                                  itemlist_ld(f"Toxic foods for dogs — {len(toxics)} foods never to feed", toxics))


def about_page():
    body = f"""
<section class="hero">
  <p class="kicker">About</p>
  <h1>About CanDogsEat — <span>and how verdicts are decided</span></h1>
  <p class="lede">CanDogsEat answers one question — “can dogs eat this?” — for {len(FOODS)} foods, in one glance, free, with no sign-up.</p>
</section>
<section>
<h2>Sources</h2>
<p>Every verdict is cross-checked against published veterinary guidance: the <a href="https://www.aspca.org/pet-care/aspca-poison-control/people-foods-avoid-feeding-your-pets?utm" rel="noopener"><strong>ASPCA Animal Poison Control</strong> people-foods list</a> (888) 426-4435, <a href="https://www.petpoisonhelpline.com/" rel="noopener"><strong>Pet Poison Helpline</strong></a> (855) 764-7661 and <strong>Merck Veterinary Manual</strong> toxicology guidance, the <strong>American Kennel Club's</strong> “can dogs eat…” veterinary library, <strong>PetMD's</strong> vet-written food guides, and <strong>VCA Hospitals'</strong> nutrition and toxicology articles. Where sources disagree, the more cautious verdict is used and the disagreement is stated on the page. Verdicts were checked on {CHECKED}; the core toxic list (chocolate, grapes and raisins, xylitol, onion family, macadamia, alcohol, caffeine) was rechecked against ASPCA guidance on 20 December 2026.</p>
<h2>The verdicts — and UNKNOWN</h2>
<ul class="notes">
<li><strong>{v_disc("s")} Safe</strong> — vets consider the food fine for dogs in the stated portions.</li>
<li><strong>{v_disc("m")} Caution</strong> — not classed toxic, but limited by fat, sugar, salt, lactose, a risky part (stones, cobs, shells) or a preparation rule — and for some caution foods the honest portion is none at all. The page states the limit and the reason; never read caution as a green light.</li>
<li><strong>{v_disc("t")} Toxic</strong> — poisonous or dangerous enough to never feed. Every toxic page carries the symptoms and the exact next steps.</li>
<li><strong>UNKNOWN</strong> — the food is not one of the {len(FOODS)} checked foods, or the exact ingredients are not known. <strong>Unknown never means safe.</strong> Do not feed it until your vet confirms it, and if your dog already ate it, call your vet or a poison line now with the packaging, amount, time and your dog's weight. A similar-sounding checked food is never used as a substitute verdict, and a mixed dish containing a toxic ingredient is treated as toxic / unknown even if its other ingredients are safe.</li>
</ul>
<h2>What this site is not</h2>
<p>{DISCLAIMER}</p>
<p>CanDogsEat is part of the WebMint fleet of free tools and guides.</p>
</section>"""
    return "/about/", page("About CanDogsEat — Sources & Method | CanDogsEat",
                            fit_desc("How CanDogsEat decides its verdicts: ASPCA, Pet Poison Helpline, Merck, AKC, PetMD and VCA sources, the three-verdict system, and its limits."),
                            "/about/", body)


def privacy_page():
    body = """
<section class="hero">
  <p class="kicker">Privacy</p>
  <h1>Privacy policy</h1>
  <p class="lede">CanDogsEat is a static information site. There are no accounts, no comments and no forms that send us your data.</p>
</section>
<section>
<h2>What we collect</h2>
<p>The site itself collects nothing about you. The instant search runs entirely in your browser. Pages may display advertising served by Adsterra; ad networks may use cookies to measure and personalise ads — you can block or clear cookies in your browser at any time. If analytics are enabled, they are aggregate page-view statistics only (which pages were visited), never tied to an identity.</p>
<h2>Links</h2>
<p>Pages link to other websites in the WebMint fleet and to veterinary sources. Those sites have their own privacy policies.</p>
<h2>Contact</h2>
<p>Via the WebMint hub at webmintpk.pages.dev.</p>
</section>"""
    return "/privacy/", page("Privacy Policy | CanDogsEat", fit_desc("CanDogsEat privacy policy: no accounts, no comments, and no data collection by the site itself — the search and tools run in your browser."), "/privacy/", body)


PAGES = {}


# ------------------------------------------------------------ fleet-push slot 23 (15 Dec 2026)
# Q5 mined (strong): safe-foods hub existed as an orphan page outside build.py
# and outside the sitemap; regenerated here from the same FOODS data so every
# rebuild keeps it. Q2+Q7 mined (strong/medium): "what do I do if my dog ate
# chocolate" + dose-by-weight explainer. Thresholds are the Merck Veterinary
# Manual methylxanthine bands (mild ~20 mg/kg, heart 40-50, seizures 60+);
# per-type concentrations are labelled approximate. Vet-first throughout:
# the calculator estimates a dose for the vet call, it never declares safety.
CHOC_TYPES = [("Milk chocolate", 2.3), ("Semisweet / standard dark", 5.3),
              ("Dark 70-85%", 8.0), ("Baking chocolate (unsweetened)", 16.0),
              ("Cocoa powder", 28.5)]

def safe_foods_page():
    safe = sorted([f for f in FOODS if f["v"] == "s"], key=lambda x: x["n"])
    caution = sum(1 for f in FOODS if f["v"] == "m")
    toxic = sum(1 for f in FOODS if f["v"] == "t")
    groups = ""
    for slug, label in CATEGORIES:
        items = [f for f in safe if f["c"] == slug]
        if items:
            groups += f"<h3>{label} ({len(items)})</h3><p>" + "".join(chip(f) for f in items) + "</p>"
    faqs = [("What human foods are safe for dogs?",
             f"Plain, unseasoned foods such as carrots, blueberries, cooked eggs, plain rice, boneless cooked chicken, green beans, pumpkin and apple slices without seeds are generally safe in small portions. This page lists all {len(safe)} foods rated safe in our {len(FOODS)}-food database, each linking to its portion and preparation page."),
            ("How much human food can a dog have?",
             "Treats and people food together should stay under about 10% of a dog's daily calories; the other 90% should be a complete dog food."),
            ("Which human foods must dogs never eat?",
             f"Chocolate, grapes and raisins, xylitol (birch sugar), onions, garlic, macadamia nuts, alcohol, caffeine, raw yeast dough and cooked bones. See the full list of {toxic} toxic foods.")]
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage",
              "mainEntity": [{"@type": "Question", "name": q,
                              "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}
    ld = '<script type="application/ld+json">' + json.dumps(faq_ld) + '</script>'
    faq_html = "".join(f"<h3>{q}</h3><p>{a}</p>" for q, a in faqs)
    body = f"""
<section class="hero">
  <p class="kicker">Safe list</p>
  <h1>What human foods are <span>safe for dogs?</span></h1>
  <p class="lede">All {len(safe)} foods rated <strong>safe</strong> in our {len(FOODS)}-food database — plain and unseasoned, in the small portions on each food's own page. Another {caution} foods are caution-only and {toxic} are toxic; both lists are linked below.</p>
</section>
<section>
<h2>Answer in 10 seconds</h2>
<p>Plain carrots, blueberries, cooked eggs, plain rice, boneless cooked chicken, green beans, pumpkin and apple slices without seeds are generally safe in small portions for most dogs. Keep all treats and people food under about 10% of daily calories. Never feed chocolate, grapes, raisins, xylitol, onions or garlic — if any was eaten, call a vet now.</p>
<h2>The safe list, by category</h2>
{groups}
<div class="ad-slot" data-slot="native"></div>
<h2>Before you share your plate</h2>
<p>Safe means plain: no salt, butter, oil, onion, garlic or seasoning, and cooked where the food's page says cooked. Work out the right amount with the <a href="/portion-calculator/">portion calculator</a>, plan a week with the <a href="/treat-planner/">treat planner</a>, and check the <a href="/toxic-foods/">toxic foods list</a> before trying anything new. Dog already ate something? Use the <a href="/my-dog-ate/">"my dog ate something" checker</a>.</p>
<h2>Questions people ask</h2>
{faq_html}
<div class="note-box"><p class="small">{DISCLAIMER}</p></div>
</section>"""
    return "/safe-human-foods-for-dogs/", page(
        "What Human Foods Are Safe for Dogs? | CanDogsEat",
        fit_desc(f"What human foods are safe for dogs? All {len(safe)} safe foods with portions and preparation, plus the toxic list to never feed."),
        "/safe-human-foods-for-dogs/", body,
        ld + itemlist_ld(f"Human foods safe for dogs — {len(safe)} foods", safe))


def chocolate_page():
    choc = BY_NAME["Chocolate"]
    rows = ""
    for kg in (2, 5, 10, 20, 30, 40):
        cells = "".join(f"<td>{round(20*kg/mg)} g</td>" for _, mg in CHOC_TYPES)
        rows += f"<tr><td>{kg} kg ({round(kg*2.205)} lb)</td>{cells}</tr>"
    head_cells = "".join(f"<th>{n}</th>" for n, _ in CHOC_TYPES)
    options = "".join(f'<option value="{mg}">{n} (about {mg} mg/g)</option>' for n, mg in CHOC_TYPES)
    faqs = [("My dog ate chocolate — what do I do first?",
             "Call your vet or a poison line now, before symptoms appear: ASPCA Poison Control (888) 426-4435 or Pet Poison Helpline (855) 764-7661. Have the wrapper, the type of chocolate, roughly how much is missing, when it happened and your dog's weight ready. Do not make your dog vomit unless a vet tells you to."),
            ("How much chocolate is dangerous for a dog?",
             "Vets measure the dose in milligrams of theobromine and caffeine per kilogram of body weight. Per the Merck Veterinary Manual, mild signs (vomiting, diarrhoea, thirst, restlessness) can start around 20 mg/kg, heart effects around 40-50 mg/kg, and tremors or seizures at 60 mg/kg or more. These are not safe limits — some dogs react to less, so call a vet for any amount."),
            ("How long after eating chocolate do dogs show symptoms?",
             choc["s"]),
            ("Is white chocolate dangerous for dogs?",
             "White chocolate has almost no theobromine, so it rarely causes true chocolate poisoning, but it is still a fat-and-sugar food that can trigger pancreatitis. Treat all chocolate as off-limits.")]
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage",
              "mainEntity": [{"@type": "Question", "name": q,
                              "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}
    ld = '<script type="application/ld+json">' + json.dumps(faq_ld) + '</script>'
    faq_html = "".join(f"<h3>{q}</h3><p>{a}</p>" for q, a in faqs)
    body = f"""
<section class="hero">
  <p class="kicker">Emergency guide</p>
  <h1>My dog ate chocolate — <span>what to do now</span></h1>
  <p class="lede">Call your vet or a poison line <strong>now</strong>, before symptoms appear. Then use the calculator below to estimate the dose in mg/kg — the number your vet will work out — so the call starts with facts.</p>
</section>
{EMERGENCY}
<section>
<h2>Estimate the dose for your vet call</h2>
<p>Chocolate contains theobromine and caffeine, which dogs metabolise far too slowly. Darker chocolate carries far more per gram. Concentrations below are approximate — products vary — so this estimate informs the vet call; it never declares an amount safe.</p>
<div class="search-box">
  <label for="choc-type">Type of chocolate</label>
  <select id="choc-type">{options}</select>
  <label for="choc-grams">How much may have been eaten (grams)</label>
  <input id="choc-grams" type="number" min="0" step="1" placeholder="e.g. 50">
  <label for="choc-weight">Your dog's weight (kg)</label>
  <input id="choc-weight" type="number" min="0" step="0.1" placeholder="e.g. 10">
  <p><button class="btn" id="choc-go" type="button">Estimate the dose</button></p>
  <div id="choc-result" aria-live="polite"></div>
</div>
<h2>How much chocolate reaches the first-signs level?</h2>
<p>Approximate grams of each type that give a dog of that weight about 20 mg/kg — the level where mild signs can begin (Merck Veterinary Manual). Heart effects start at about twice these amounts, seizures at about three times. <strong>These are not safe limits.</strong></p>
<table class="data"><tr><th>Dog's weight</th>{head_cells}</tr>{rows}</table>
<div class="ad-slot" data-slot="native"></div>
<h2>What to do, step by step</h2>
<ol>
<li>Move your dog away and pick up what is left, including wrappers and foil.</li>
<li>Keep the wrapper or box — the type and cocoa percentage matter most.</li>
<li>Estimate how much is missing and roughly when it was eaten.</li>
<li>Call your vet, an emergency clinic, ASPCA Poison Control (888) 426-4435 or Pet Poison Helpline (855) 764-7661 — even if your dog looks fine. Signs usually start 6-12 hours after eating.</li>
<li>Do not make your dog vomit unless a vet or poison line tells you to.</li>
</ol>
<h2>Symptoms to watch for</h2>
<p>{choc["s"]}</p>
<p>Full profile: <a href="/foods/{choc["slug"]}/">can dogs eat chocolate?</a> Ate something else as well? Run it through the <a href="/my-dog-ate/">"my dog ate something" checker</a> or browse the <a href="/toxic-foods/">toxic foods list</a>.</p>
<h2>Questions people ask</h2>
{faq_html}
<div class="note-box"><p class="small">{DISCLAIMER}</p></div>
</section>
<script>
document.getElementById('choc-go').addEventListener('click', function () {{
  var sel = document.getElementById('choc-type');
  var mgPerG = parseFloat(sel.value);
  var grams = parseFloat(document.getElementById('choc-grams').value);
  var kg = parseFloat(document.getElementById('choc-weight').value);
  var out = document.getElementById('choc-result');
  if (!(grams > 0) || !(kg > 0)) {{ out.innerHTML = '<p>Enter the amount eaten and your dog\'s weight first.</p>'; return; }}
  var dose = grams * mgPerG / kg;
  var band = dose < 20 ? 'below the level where mild signs usually start — but some dogs react to less, and products vary. Still call your vet.'
    : dose < 40 ? 'at or above the level where mild signs (vomiting, diarrhoea, thirst, restlessness) can start. Call your vet now.'
    : dose < 60 ? 'in the range where heart effects (racing or irregular heartbeat) can occur. Call your vet or an emergency clinic now.'
    : 'in the range where tremors and seizures can occur. Go to an emergency vet now and call on the way.';
  var summary = 'Dog ate chocolate: ' + sel.options[sel.selectedIndex].text.split(' (')[0] + ', about ' + grams + ' g, dog weighs ' + kg + ' kg, estimated dose about ' + dose.toFixed(0) + ' mg/kg.';
  out.innerHTML = '<p><strong>Estimated dose: about ' + dose.toFixed(0) + ' mg/kg</strong> — ' + band + '</p>'
    + '<p class="small">' + summary + '</p>'
    + '<p><button class="btn" type="button" id="choc-copy">Copy summary for the vet call</button></p>';
  document.getElementById('choc-copy').addEventListener('click', function () {{
    if (navigator.clipboard) navigator.clipboard.writeText(summary);
    this.textContent = 'Copied';
  }});
}});
</script>"""
    return "/my-dog-ate-chocolate/", page(
        "My Dog Ate Chocolate — Dose by Weight | CanDogsEat",
        fit_desc("My dog ate chocolate: what to do now, how much is dangerous for your dog's weight, dose calculator in mg/kg, symptoms and emergency numbers."),
        "/my-dog-ate-chocolate/", body, ld)


def build():
    PAGES["index.html"] = homepage()
    for f in FOODS:
        path, html = food_page(f)
        PAGES[path.strip("/") + "/index.html"] = html
    for slug, label in CATEGORIES:
        path, html = category_page(slug, label)
        PAGES[path.strip("/") + "/index.html"] = html
    for fn in (az_page, toxic_page, about_page, privacy_page, checker_page, calculator_page, sweep_page, planner_page, safe_foods_page, chocolate_page):
        path, html = fn()
        PAGES[path.strip("/") + "/index.html"] = html
    PAGES["404.html"] = head("Page not found | CanDogsEat", "That page does not exist.", "/404.html", noindex=True) + """
<section class="hero"><h1>That page has <span>run off</span></h1>
<p class="lede">The page you asked for does not exist. Try the <a href="/">food search</a> or the <a href="/a-z/">A–Z list</a>.</p>
<p class="unknown-rule">Looking for a food that is not listed? Its verdict is <strong>UNKNOWN</strong> — unknown never means safe. Do not feed it until your vet confirms it; if your dog already ate it, call your vet, ASPCA Poison Control (888) 426-4435 or Pet Poison Helpline (855) 764-7661 now.</p></section>
""" + foot()

    for rel, html in PAGES.items():
        dest = os.path.join(ROOT, rel)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, "w") as fh:
            fh.write(html)

    # sitemap
    urls = ["/"] + [f"/foods/{f['slug']}/" for f in FOODS] + \
           [f"/category/{s}/" for s, _ in CATEGORIES] + ["/my-dog-ate/", "/portion-calculator/", "/danger-sweep/", "/treat-planner/", "/safe-human-foods-for-dogs/", "/my-dog-ate-chocolate/", "/toxic-foods/", "/a-z/", "/about/", "/privacy/"]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        pr = "1.0" if u == "/" else ("0.9" if u.startswith("/foods/") else "0.7")
        sm.append(f"<url><loc>{BASE}{u}</loc><lastmod>{PAGE_MODIFIED_ISO}</lastmod><priority>{pr}</priority></url>")
    sm.append("</urlset>")
    with open(os.path.join(ROOT, "sitemap.xml"), "w") as fh:
        fh.write("\n".join(sm))
    with open(os.path.join(ROOT, "robots.txt"), "w") as fh:
        fh.write(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
    with open(os.path.join(ROOT, INDEXNOW_KEY + ".txt"), "w") as fh:
        fh.write(INDEXNOW_KEY)
    data = [{"n": f["n"], "s": f["slug"], "v": f["v"], "c": CAT_LABEL[f["c"]],
             "a": [k for k, tgt in ALIASES.items() if tgt == f["n"]],
             "why": f["w"], "amt": f["a"], "prep": f["p"],
             "sym": resolved_symptoms(f), "act": resolved_action(f),
             "por": extract_portions(f)} for f in FOODS]
    with open(os.path.join(ROOT, "assets/data/foods.json"), "w") as fh:
        json.dump(data, fh)
    print(f"Built {len(PAGES)} pages, {len(urls)} sitemap URLs, {len(FOODS)} foods.")


if __name__ == "__main__":
    build()
