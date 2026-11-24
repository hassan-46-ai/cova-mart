#!/usr/bin/env python3
"""Open Food Facts / Open Beauty Facts -> products CSV: real packaged products WITH real front-of-pack photos.

    pip install requests
    python3 tools/off_to_csv.py --country egypt,saudi-arabia,united-arab-emirates --limit 3000 --download --estimate-prices --out products_off.csv
    python3 tools/off_to_csv.py --source beauty --country egypt,saudi-arabia --download --estimate-prices --out products_off.csv   # adds Personal Care

* RESUMABLE: it saves after every page. If your internet drops, just run the SAME command again: it continues where it
  stopped (add --fresh to start over). Both sources can be written into the same CSV.
* Open Food Facts = food & drinks (ODbL; photos CC BY-SA). Egypt has only ~1,000 products in it, so add neighbouring
  countries that sell the same brands. Open Beauty Facts (--source beauty) covers shampoo, soap, toothpaste... (smaller).
  Nothing open exists for cleaning products: the app hides categories that have no products.
* PRICES are not in either database. `price` is empty, or ESTIMATED with --estimate-prices. Put your real prices in
  (match on `barcode`) before going live. Rows without a price are skipped by server/load_data.py.
* --download saves each photo to server/images/<barcode>.jpg so your server serves them itself.
* BEST QUALITY, FULLY AUTOMATIC (no photos or barcodes needed from you):
      python3 tools/off_to_csv.py --country egypt,saudi-arabia,united-arab-emirates --limit 1500 --cutout --estimate-prices --fresh
  It downloads the FULL-RESOLUTION original of each front photo (not the 400 px preview), REJECTS tiny / blurry / odd
  photos (those products are dropped, so only good-looking ones stay), removes the background with AI and saves a clean
  800x800 transparent WebP per product. Needs:  pip install "rembg[cpu]" pillow requests   (a ~170 MB model downloads once).
  About 3-6 seconds per product on a normal PC: 1500 products take a couple of hours - leave it running; Ctrl+C or a
  network drop is safe, run the same command again to continue.
* Arabic names are rarely available: `name_ar` copies the English name when missing - translate that column.
* Categories come from the database's tags first, then from words in the product name (--no-name-rules turns that off).
  Skim the CSV: remove wrong rows. Credit "Open Food Facts contributors" is in the app's About dialog.
* Search limit is ~10 requests/minute, so the script waits between pages.
"""
import argparse
import csv
import io
import json
import re
import sys
import time
from collections import Counter
from pathlib import Path

import requests
from PIL import Image, ImageFilter, ImageOps, ImageStat

from catalog_meta import ROOT, h, money_round
from make_packshots import trim_and_center

SOURCES = {"food": "https://world.openfoodfacts.org", "beauty": "https://world.openbeautyfacts.org"}
BASE = SOURCES["food"]
UA = {"User-Agent": "CovaMartCatalogTool/1.0 (contact: owner@covamart.example)"}
FIELDS = "code,product_name,product_name_en,product_name_ar,brands,quantity,categories_tags,image_front_url,image_front_small_url"
IMAGES = ROOT / "server" / "images"

# first match wins: (OFF category tag, Cova category, Cova sub-category)
RULES = [
    ("en:milks", "dairy", "milk"), ("en:plant-based-milks", "dairy", "milk"), ("en:yogurts", "dairy", "yogurt"),
    ("en:fermented-milks", "dairy", "yogurt"), ("en:cheeses", "dairy", "cheese"), ("en:cream-cheeses", "dairy", "cheese"),
    ("en:butters", "dairy", "butter"), ("en:creams", "dairy", "butter"), ("en:eggs", "dairy", "eggs"),
    ("en:dairy-desserts", "dairy", "dessert"), ("en:puddings", "dairy", "dessert"),
    ("en:breads", "bakery", "bread"), ("en:sliced-breads", "bakery", "toast"), ("en:pastries", "bakery", "pastry"),
    ("en:croissants", "bakery", "pastry"), ("en:cakes", "bakery", "cake"), ("en:rusks", "bakery", "rusk"),
    ("en:coffees", "coffee", "coffee"), ("en:instant-coffees", "coffee", "coffee"), ("en:herbal-teas", "coffee", "herbal"),
    ("en:teas", "coffee", "tea"), ("en:hot-chocolates", "coffee", "herbal"), ("en:syrups", "coffee", "syrup"),
    ("en:iced-teas", "drinks", "cold"), ("en:malt-beverages", "drinks", "cold"), ("en:waters", "drinks", "water"),
    ("en:energy-drinks", "drinks", "energy"), ("en:sports-drinks", "drinks", "energy"),
    ("en:carbonated-drinks", "drinks", "soda"), ("en:sodas", "drinks", "soda"), ("en:colas", "drinks", "soda"),
    ("en:fruit-juices", "drinks", "juice"), ("en:juices", "drinks", "juice"), ("en:nectars", "drinks", "juice"),
    ("en:fruit-based-beverages", "drinks", "juice"),
    ("en:chips-and-crisps", "snacks", "chips"), ("en:crisps", "snacks", "chips"), ("en:salty-snacks", "snacks", "chips"),
    ("en:popcorn", "snacks", "chips"), ("en:nuts", "snacks", "nuts"), ("en:seeds", "snacks", "nuts"),
    ("en:chocolates", "snacks", "choc"), ("en:chocolate-bars", "snacks", "choc"), ("en:cocoa-and-chocolate-products", "snacks", "choc"),
    ("en:biscuits", "snacks", "biscuit"), ("en:cookies", "snacks", "biscuit"), ("en:biscuits-and-cakes", "snacks", "biscuit"),
    ("en:wafers", "snacks", "biscuit"), ("en:candies", "snacks", "candy"), ("en:chewing-gum", "snacks", "candy"),
    ("en:confectioneries", "snacks", "candy"), ("en:gummi-candies", "snacks", "candy"), ("en:halva", "snacks", "candy"),
    ("en:rices", "pantry", "rice"), ("en:legumes", "pantry", "rice"), ("en:cereal-grains", "pantry", "rice"),
    ("en:pastas", "pantry", "pasta"), ("en:noodles", "pantry", "pasta"), ("en:instant-noodles", "pantry", "pasta"),
    ("en:vegetable-oils", "pantry", "oil"), ("en:olive-oils", "pantry", "oil"), ("en:oils", "pantry", "oil"),
    ("en:sugars", "pantry", "oil"), ("en:salts", "pantry", "oil"), ("en:flours", "pantry", "oil"),
    ("en:canned-foods", "pantry", "canned"), ("en:canned-fishes", "pantry", "canned"), ("en:canned-vegetables", "pantry", "canned"),
    ("en:tuna", "pantry", "canned"), ("en:pickles", "pantry", "canned"), ("en:olives", "pantry", "canned"),
    ("en:spices", "pantry", "spices"), ("en:seasonings", "pantry", "spices"), ("en:herbs", "pantry", "spices"),
    ("en:sauces", "pantry", "sauces"), ("en:condiments", "pantry", "sauces"), ("en:ketchups", "pantry", "sauces"),
    ("en:mayonnaises", "pantry", "sauces"), ("en:vinegars", "pantry", "sauces"),
    ("en:honeys", "pantry", "spreads"), ("en:jams", "pantry", "spreads"), ("en:spreads", "pantry", "spreads"),
    ("en:chocolate-spreads", "pantry", "spreads"), ("en:peanut-butters", "pantry", "spreads"),
    ("en:breakfast-cereals", "pantry", "spreads"), ("en:cereals-and-potatoes", "pantry", "spreads"),
    ("en:ice-creams", "frozen", "ice"), ("en:frozen-vegetables", "frozen", "veg"), ("en:frozen-meats", "frozen", "meat"),
    ("en:frozen-fishes", "frozen", "seafood"), ("en:frozen-foods", "frozen", "ready"), ("en:frozen-ready-made-meals", "frozen", "ready"),
]
BASE_PRICE = {"dairy": 40, "bakery": 30, "coffee": 90, "drinks": 22, "snacks": 28, "pantry": 45, "frozen": 70, "care": 75}

# generic tags (used only when nothing more specific matched)
GENERIC_RULES = [
    ("en:beverages", "drinks", "cold"), ("en:beverages-and-beverages-preparations", "drinks", "cold"),
    ("en:snacks", "snacks", "chips"), ("en:sweet-snacks", "snacks", "candy"), ("en:bars", "snacks", "biscuit"),
    ("en:dairies", "dairy", "milk"), ("en:dairy-substitutes", "dairy", "milk"),
]

BEAUTY_RULES = [
    ("en:shampoos", "care", "hair"), ("en:hair-conditioners", "care", "hair"), ("en:conditioners", "care", "hair"),
    ("en:hair-care", "care", "hair"), ("en:hair-masks", "care", "hair"), ("en:hair-styling-products", "care", "hair"),
    ("en:shower-gels", "care", "body"), ("en:body-lotions", "care", "body"), ("en:soaps", "care", "body"),
    ("en:hand-soaps", "care", "body"), ("en:bath-products", "care", "body"), ("en:body-care", "care", "body"),
    ("en:toothpastes", "care", "oral"), ("en:mouthwashes", "care", "oral"), ("en:toothbrushes", "care", "oral"),
    ("en:oral-care", "care", "oral"), ("en:deodorants", "care", "deo"), ("en:antiperspirants", "care", "deo"),
    ("en:face-creams", "care", "skin"), ("en:facial-cleansers", "care", "skin"), ("en:face-cleansers", "care", "skin"),
    ("en:sunscreens", "care", "skin"), ("en:lip-balms", "care", "skin"), ("en:hand-creams", "care", "skin"),
    ("en:moisturizing-creams", "care", "skin"), ("en:skin-care", "care", "skin"), ("en:face-care", "care", "skin"),
    ("en:wet-wipes", "care", "hygiene"), ("en:sanitary-napkins", "care", "hygiene"), ("en:diapers", "care", "hygiene"),
    ("en:razors", "care", "hygiene"), ("en:shaving-foams", "care", "hygiene"), ("en:tissues", "care", "hygiene"),
    ("en:cotton-pads", "care", "hygiene"), ("en:hand-sanitizers", "care", "hygiene"),
]

# word fallbacks, checked in order, on the product name (case-insensitive)
NAME_RULES = [
    (r"ice cream|gelato", "frozen", "ice"),
    (r"peanut butter|chocolate spread|hazelnut spread|nutella|\bspread\b", "pantry", "spreads"),
    (r"chocolate|choco\b|cocoa|praline|truffle", "snacks", "choc"),
    (r"wafer|biscuit|cookie|cracker|digestive|shortbread|maamoul|rusk|bar\b", "snacks", "biscuit"),
    (r"chips|crisps|popcorn|pretzel|puffs|nachos|tortilla", "snacks", "chips"),
    (r"candy|candies|gummy|\bgum\b|lollipop|marshmallow|jelly|toffee|halawa|halva", "snacks", "candy"),
    (r"almond|cashew|pistachio|peanut|hazelnut|walnut|\bnuts?\b|seeds|raisin", "snacks", "nuts"),
    (r"yogh?urt|laban|kefir", "dairy", "yogurt"),
    (r"cheese|mozzarella|cheddar|feta|labneh", "dairy", "cheese"),
    (r"\bmilk\b", "dairy", "milk"),
    (r"\bbutter\b|ghee|margarine|\bcream\b", "dairy", "butter"),
    (r"\beggs?\b", "dairy", "eggs"),
    (r"bread|toast|\bbun\b|croissant|pita", "bakery", "bread"),
    (r"cake|muffin|donut|brownie|pastry|\bpie\b", "bakery", "cake"),
    (r"coffee|espresso|cappuccino|latte", "coffee", "coffee"),
    (r"iced tea|malt", "drinks", "cold"),
    (r"\btea\b|herbal|chamomile|hibiscus", "coffee", "tea"),
    (r"energy drink|sports drink", "drinks", "energy"),
    (r"water", "drinks", "water"),
    (r"soda|cola|carbonated|soft drink|sparkling|lemon lime", "drinks", "soda"),
    (r"juice|nectar|squash|smoothie", "drinks", "juice"),
    (r"noodle|pasta|spaghetti|macaroni|vermicelli", "pantry", "pasta"),
    (r"rice|lentil|chickpea|beans|oats|bulgur|couscous", "pantry", "rice"),
    (r"\boil\b|sugar|\bsalt\b|flour|molasses", "pantry", "oil"),
    (r"tuna|sardine|canned|pickle|olives|sweet corn", "pantry", "canned"),
    (r"spice|pepper|cumin|seasoning|curry|cinnamon", "pantry", "spices"),
    (r"sauce|ketchup|mayonnaise|mustard|vinegar|dressing|tahini", "pantry", "sauces"),
    (r"honey|jam\b|marmalade|cereal|corn flakes|granola|muesli", "pantry", "spreads"),
    (r"frozen", "frozen", "ready"),
]
BEAUTY_NAME_RULES = [
    (r"shampoo|conditioner|hair", "care", "hair"),
    (r"toothpaste|mouthwash|toothbrush|dental", "care", "oral"),
    (r"deodorant|roll-on|antiperspirant", "care", "deo"),
    (r"shower|soap|body lotion|body wash|hand wash|bath", "care", "body"),
    (r"wipes|pads|diaper|razor|shaving|tissue|sanitizer|cotton", "care", "hygiene"),
    (r"cream|face|sun|spf|lip|serum|moistur|skin", "care", "skin"),
]
SKIP_TAGS = {"en:non-food-products", "en:open-beauty-facts", "en:open-products-facts", "en:incorrect-product-type",
             "en:dietary-supplements", "en:pet-foods", "en:alcoholic-beverages", "en:beers", "en:wines"}


def map_category(tags, name="", source="food", name_rules=True):
    """tag rules first, then the product name, then generic tags."""
    if SKIP_TAGS.intersection(tags):
        return "skip"
    rules = BEAUTY_RULES if source == "beauty" else RULES
    for tag, cat, sub in rules:
        if tag in tags:
            return cat, sub
    if name_rules:
        for pattern, cat, sub in (BEAUTY_NAME_RULES if source == "beauty" else NAME_RULES):
            if re.search(pattern, name.lower()):
                return cat, sub
    if source == "food":
        for tag, cat, sub in GENERIC_RULES:
            if tag in tags:
                return cat, sub
    return None


def unit_of(quantity):
    m = re.match(r"^\s*([\d.,]+)\s*([a-zA-Z]+)", quantity or "")
    if not m:
        return "1 pc"
    n = m.group(1).replace(",", ".")
    u = {"g": "g", "gr": "g", "kg": "kg", "ml": "ml", "l": "L", "cl": "cl", "pcs": "pcs", "pc": "pcs"}.get(m.group(2).lower())
    if u == "cl":
        return f"{float(n) * 10:g} ml"
    return f"{n} {u}" if u else "1 pc"


def size_factor(unit):
    m = re.match(r"^([\d.]+)\s*(\w+)$", unit)
    if not m:
        return 1.0
    n, u = float(m.group(1)), m.group(2)
    grams = n * (1000 if u in ("kg", "L") else 1) if u in ("g", "kg", "ml", "L") else 250
    return max(0.4, min(3.0, grams / 250))


def nice_name(name, brand):
    def tidy(t):
        t = re.sub(r"\s+", " ", t).strip()
        return t.title() if (t.islower() or t.isupper()) else t

    name, brand = tidy(name), tidy(brand or "")
    return f"{brand} {name}" if brand and brand.lower() not in name.lower() else name


class NetworkDown(RuntimeError):
    pass


def get(url, params, tries=8):
    """GET json. Waits and retries (10s, 20s, 40s, 80s, 120s...) so short internet / DNS hiccups don't lose data."""
    for attempt in range(tries):
        try:
            r = requests.get(url, params=params, headers=UA, timeout=60)
            if r.status_code in (429, 500, 502, 503, 504):
                raise requests.RequestException(f"HTTP {r.status_code}")
            r.raise_for_status()
            return r.json()
        except (requests.RequestException, ValueError) as e:
            if attempt == tries - 1:
                raise NetworkDown(str(e))
            wait = min(120, 10 * 2 ** attempt)
            print(f"   network problem ({type(e).__name__}) - retrying in {wait}s ({attempt + 1}/{tries - 1})")
            time.sleep(wait)
    return {}


def fetch_page(base, country, page):
    params = {"page_size": 100, "page": page, "fields": FIELDS, "sort_by": "unique_scans_n"}
    if country != "world":
        params["countries_tags_en"] = country
    data = get(f"{base}/api/v2/search", params)
    if data.get("products"):
        return data["products"]
    # fallback: the older search endpoint (same data)
    old = {"action": "process", "json": 1, "page_size": 100, "page": page, "fields": FIELDS, "sort_by": "unique_scans_n"}
    if country != "world":
        old.update({"tagtype_0": "countries", "tag_contains_0": "contains", "tag_0": country})
    return get(f"{base}/cgi/search.pl", old).get("products", [])


def download(url, code):
    """Saves the photo and returns its file name. If it keeps failing, returns the remote URL instead
    (the app can show URLs too), so a product is never dropped because of a network hiccup."""
    IMAGES.mkdir(parents=True, exist_ok=True)
    target = IMAGES / f"{code}.jpg"
    if target.exists():
        return target.name
    for attempt in range(3):
        try:
            r = requests.get(url, headers=UA, timeout=60)
            if r.status_code == 200 and len(r.content) > 2000:
                target.write_bytes(r.content)
                return target.name
            if r.status_code == 404:
                return None  # the photo really does not exist
        except requests.RequestException:
            time.sleep(3 * (attempt + 1))
    return url


def fetch_bytes(url, tries=4):
    """Image bytes, None if the file does not exist. Network trouble is retried, then raised (progress is saved)."""
    for attempt in range(tries):
        try:
            r = requests.get(url, headers=UA, timeout=60)
            if r.status_code == 404:
                return None
            r.raise_for_status()
            return r.content
        except requests.RequestException as e:
            if attempt == tries - 1:
                raise NetworkDown(str(e))
            time.sleep(5 * (attempt + 1))
    return None


_LAPLACIAN = ImageFilter.Kernel((3, 3), [0, 1, 0, 1, -4, 1, 0, 1, 0], scale=1, offset=128)


def photo_problem(img, min_side, min_sharp):
    """Why this photo is not good enough (None = good)."""
    w, h_ = img.size
    if min(w, h_) < min_side:
        return "small"
    if max(w, h_) / min(w, h_) > 3:
        return "odd-shape"
    g = img.convert("L").resize((512, 512), Image.LANCZOS)
    sharp = ImageStat.Stat(g.filter(_LAPLACIAN)).var[0]  # fine-detail energy: blur makes it collapse
    return "blurry" if sharp < min_sharp else None


def make_photo(url, code, args, session, stats):
    """Full-resolution original -> quality gate -> background removed -> 800x800 transparent WebP. Returns file name."""
    target = IMAGES / (f"{code}.webp" if args.cutout else f"{code}.jpg")
    if target.exists():
        return target.name
    full = re.sub(r"\.(?:100|200|400)\.jpg$", ".full.jpg", url)  # OFF keeps the original upload as ".full.jpg"
    data = None
    for candidate in dict.fromkeys([full, url]):
        data = fetch_bytes(candidate)
        if data:
            break
    if not data:
        stats["no photo file"] += 1
        return None
    try:
        img = ImageOps.exif_transpose(Image.open(io.BytesIO(data))).convert("RGB")
    except Exception:
        stats["unreadable"] += 1
        return None
    problem = photo_problem(img, args.min_side, args.min_sharp)
    if problem and not args.keep_low_quality:
        stats[problem] += 1
        return None
    IMAGES.mkdir(parents=True, exist_ok=True)
    if not args.cutout:
        img.thumbnail((1000, 1000))
        img.save(target, quality=88)
        return target.name
    img.thumbnail((1600, 1600))
    from rembg import remove
    cut = remove(img, session=session)
    alpha = cut.getchannel("A").point(lambda a: 255 if a > 16 else 0)
    if sum(alpha.getdata()) / 255 < 0.10 * cut.width * cut.height:  # the AI removed (almost) everything
        stats["cut-out failed"] += 1
        return None
    result = trim_and_center(cut, 800)
    result.save(target, "WEBP", quality=88, method=6)
    time.sleep(0.2)
    return target.name


COLS = ["sku", "category", "sub", "name_en", "name_ar", "price", "old_price", "unit", "barcode", "brand", "image", "in_stock"]


def save(out, rows, state):
    with open(out, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(rows)
    Path(str(out) + ".state.json").write_text(json.dumps(state), encoding="utf-8")


def main():
    global BASE
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", choices=["food", "beauty"], default="food")
    ap.add_argument("--country", default="egypt", help="comma separated country tags, or 'world'")
    ap.add_argument("--limit", type=int, default=1500, help="stop after this many products in the CSV")
    ap.add_argument("--cap", type=int, default=0, help="max products per Cova category (0 = no cap)")
    ap.add_argument("--download", action="store_true", help="save photos to server/images/ (recommended)")
    ap.add_argument("--estimate-prices", action="store_true", help="fill ESTIMATED prices (EGP) - replace before launch")
    ap.add_argument("--cutout", action="store_true", help="BEST: full-res photo + quality filter + background removal -> <barcode>.webp")
    ap.add_argument("--hires", action="store_true", help="full-resolution originals (implied by --cutout)")
    ap.add_argument("--min-side", type=int, default=500, help="reject photos smaller than this many pixels (default 500)")
    ap.add_argument("--min-sharp", type=float, default=100, help="reject blurry photos: sharp photos score ~300-600+, blurry ones <100 (lower = more permissive, 0 = off)")
    ap.add_argument("--keep-low-quality", action="store_true", help="keep products whose photo failed the quality check")
    ap.add_argument("--no-name-rules", action="store_true", help="map categories from database tags only")
    ap.add_argument("--fresh", action="store_true", help="ignore a previous run and start over")
    ap.add_argument("--out", default="products_off.csv")
    args = ap.parse_args()
    BASE = SOURCES[args.source]

    out = Path(args.out)
    state_file = Path(str(out) + ".state.json")
    rows, state = [], {"pages": {}, "done": [], "rejected": []}
    if out.exists() and not args.fresh:
        with open(out, encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
        if state_file.exists():
            state = json.loads(state_file.read_text(encoding="utf-8"))
        print(f"Resuming: {len(rows)} products already in {out}")
    state.setdefault("rejected", [])
    seen = {r["sku"] for r in rows} | set(state["rejected"])
    stats = Counter()
    session = None
    if args.cutout:
        try:
            from rembg import new_session
        except ImportError:
            sys.exit('Install the background remover first:  pip install "rembg[cpu]" pillow requests')
        session = new_session("isnet-general-use")
    per_cat = Counter(r["category"] for r in rows)
    unmapped, skipped = Counter(), 0

    try:
        for country in [c.strip() for c in args.country.split(",") if c.strip()]:
            key = f"{args.source}:{country}"
            if key in state["done"]:
                continue
            page = state["pages"].get(key, 0) + 1
            while len(rows) < args.limit:
                try:
                    products = fetch_page(BASE, country, page)
                except NetworkDown as e:
                    save(out, rows, state)
                    sys.exit(f"\nNo internet connection ({e}).\nSaved {len(rows)} products. Run the SAME command again to continue.")
                if not products:
                    state["done"].append(key)
                    print(f"[{key}] finished (no more products)")
                    break
                for p in products:
                    code = p.get("code")
                    name = (p.get("product_name_en") or p.get("product_name") or "").strip()
                    image = p.get("image_front_url") or p.get("image_front_small_url")
                    tags = p.get("categories_tags") or []
                    if not code or code in seen or len(name) < 3 or not image:
                        skipped += 1
                        continue
                    mapped = map_category(tags, name, args.source, not args.no_name_rules)
                    if mapped == "skip":
                        skipped += 1
                        continue
                    if not mapped:
                        skipped += 1
                        unmapped.update(t for t in tags[:3])
                        continue
                    cat, sub = mapped
                    if args.cap and per_cat[cat] >= args.cap:
                        continue
                    if args.cutout or args.hires:
                        try:
                            image = make_photo(image, code, args, session, stats)
                        except NetworkDown as e:
                            save(out, rows, state)
                            sys.exit(f"\\nNo internet connection ({e}).\\nSaved {len(rows)} products. Run the SAME command again to continue.")
                        if not image:
                            state["rejected"].append(code)
                            seen.add(code)
                            skipped += 1
                            continue
                    elif args.download:
                        image = download(image, code)
                        if not image:
                            skipped += 1
                            continue
                    seen.add(code)
                    per_cat[cat] += 1
                    brand = (p.get("brands") or "").split(",")[0].strip()
                    en = nice_name(name, brand)
                    unit = unit_of(p.get("quantity"))
                    price = ""
                    if args.estimate_prices:
                        price = money_round(BASE_PRICE[cat] * (0.7 + (h(code) % 50) / 100) * (0.6 + size_factor(unit) * 0.5))
                    rows.append({
                        "sku": code, "category": cat, "sub": sub, "name_en": en,
                        "name_ar": (p.get("product_name_ar") or "").strip() or en, "price": price, "old_price": "",
                        "unit": unit, "barcode": code, "brand": brand, "image": image, "in_stock": 1,
                    })
                    if len(rows) >= args.limit:
                        break
                state["pages"][key] = page
                save(out, rows, state)  # progress is saved after every page
                print(f"[{key}] page {page}: {len(rows)} products so far ({skipped} skipped: no photo / name / category)")
                page += 1
                time.sleep(7)  # search limit is about 10 requests per minute
    except KeyboardInterrupt:
        print("\nStopped - progress saved. Run the same command again to continue.")

    save(out, rows, state)
    print(f"\n{len(rows)} products -> {out}   per category: {dict(per_cat)}")
    if stats:
        print("Photos rejected / failed:", dict(stats), "(those products were left out; use --keep-low-quality to keep them)")
    if unmapped:
        print("Frequent categories I could not map (add them to RULES in this file to get more products):")
        for tag, n in unmapped.most_common(10):
            print(f"   {n:4d}  {tag}")
    print("Next: put real prices in the `price` column (empty rows are skipped), then:  python server/load_data.py", out)


if __name__ == "__main__":
    main()
