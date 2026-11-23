#!/usr/bin/env python3
"""Build an offline Cova Mart catalogue from barcode-named files in server/images.

Run from the project root:
    python tools/import_local_products.py

Open Food Facts is used ONCE during import to identify barcodes. The finished
Flutter app uses only bundled JSON + assets/products/*.jpg and needs no API.
The script is resumable and caches every lookup in tools/off_cache.json.
"""
from __future__ import annotations
import argparse, json, re, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IMAGES = ROOT / 'server' / 'images'
ASSETS = ROOT / 'assets' / 'products'
CATALOG = ROOT / 'assets' / 'data' / 'catalog.json'
CACHE = ROOT / 'tools' / 'off_cache.json'
API = 'https://world.openfoodfacts.org/api/v2/product/{}.json?fields=code,status,product_name,product_name_en,product_name_ar,brands,quantity,categories,categories_tags,image_front_url'
UA = 'CovaMartOfflineCatalog/1.0 (local catalogue import)'

# Existing app category/subcategory IDs.
CAT_RULES = [
 ('care','hair', ['shampoo','conditioner','hair','شامبو','شعر']),
 ('care','body', ['soap','body wash','shower','bath','صابون','استحمام']),
 ('care','oral', ['toothpaste','toothbrush','mouthwash','oral','معجون اسنان','فرشاة']),
 ('care','skin', ['skin','face cream','sunscreen','moistur','بشرة','كريم']),
 ('care','deo', ['deodorant','antiperspirant','مزيل عرق']),
 ('care','hygiene', ['baby','diaper','sanitary','tissue','hygiene','حفاض','فوط']),
 ('home','laundry', ['laundry','detergent','fabric softener','washing','غسيل','مسحوق']),
 ('home','dish', ['dishwash','dish soap','washing-up','أطباق']),
 ('home','clean', ['cleaner','bleach','disinfect','cleaning','منظف','مطهر','كلور']),
 ('home','paper', ['paper towel','toilet paper','foil','napkin','مناديل','ورق']),
 ('frozen','ice', ['ice cream','gelato','آيس كريم']),
 ('frozen','seafood', ['fish','shrimp','seafood','سمك','جمبري']),
 ('frozen','meat', ['chicken','beef','meat','sausage','burger','دجاج','لحم']),
 ('frozen','veg', ['frozen vegetable','frozen potato','frozen peas','مجمد']),
 ('frozen','ready', ['frozen meal','pizza','ready meal','spring roll','بيتزا']),
 ('dairy','milk', ['milk','حليب','لبن']),
 ('dairy','yogurt', ['yogurt','yoghurt','laban','زبادي']),
 ('dairy','cheese', ['cheese','جبن']),
 ('dairy','butter', ['butter','cream','ghee','زبدة','قشطة','سمن']),
 ('dairy','eggs', ['egg','بيض']),
 ('bakery','bread', ['bread','loaf','خبز','عيش']),
 ('bakery','toast', ['toast','bun','burger bun','توست']),
 ('bakery','cake', ['cake','biscuit cake','كعك','كيك']),
 ('bakery','pastry', ['pastry','croissant','pie','معجنات','كرواسون']),
 ('coffee','coffee', ['coffee','espresso','قهوة']),
 ('coffee','tea', ['tea','شاي']),
 ('coffee','herbal', ['herbal tea','infusion','يانسون','نعناع']),
 ('drinks','water', ['water','مياه']),
 ('drinks','soda', ['soda','cola','carbonated','soft drink','مشروب غازي']),
 ('drinks','juice', ['juice','nectar','عصير']),
 ('drinks','energy', ['energy drink','sports drink','طاقة']),
 ('snacks','chips', ['chips','crisps','snack','شيبسي']),
 ('snacks','nuts', ['nuts','peanut','almond','pistachio','مكسرات','سوداني']),
 ('snacks','choc', ['chocolate','cocoa','شوكولاتة']),
 ('snacks','biscuit', ['biscuit','cookie','wafer','بسكويت']),
 ('snacks','candy', ['candy','gum','sweet','حلوى','لبان']),
 ('pantry','rice', ['rice','grain','lentil','beans','عدس','أرز','فول']),
 ('pantry','pasta', ['pasta','noodle','spaghetti','مكرونة','نودلز']),
 ('pantry','oil', ['oil','sugar','flour','salt','زيت','سكر','دقيق','ملح']),
 ('pantry','canned', ['canned','tuna','sardine','tomato paste','معلب','تونة','سردين']),
 ('pantry','spices', ['spice','pepper','cumin','cinnamon','بهارات','فلفل','كمون']),
 ('pantry','sauces', ['sauce','ketchup','mayonnaise','mustard','vinegar','صلصة','كاتشب','مايونيز']),
 ('pantry','spreads', ['jam','honey','cereal','spread','مربى','عسل']),
 ('produce','fruit', ['fruit','apple','banana','orange','mango','تفاح','موز','برتقال','فاكهة']),
 ('produce','veg', ['vegetable','tomato','potato','onion','cucumber','خضار','طماطم','بطاطس']),
 ('produce','herbs', ['herb','parsley','mint','basil','بقدونس','نعناع']),
 ('produce','dried', ['date','raisin','dried fruit','تمر','زبيب']),
]

def category_for(product):
    text = ' '.join([str(product.get(k) or '') for k in ('categories','product_name','product_name_en','product_name_ar','brands')]).lower()
    tags = ' '.join(product.get('categories_tags') or []).lower()
    hay = text + ' ' + tags.replace('-', ' ').replace(':', ' ')
    for cat, sub, words in CAT_RULES:
        if any(w in hay for w in words):
            return cat, sub
    return 'pantry', 'spreads'

def clean_name(value):
    value = re.sub(r'\s+', ' ', str(value or '')).strip()
    return value[:100]

def lookup(code):
    url = API.format(urllib.parse.quote(code))
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept': 'application/json'})
    with urllib.request.urlopen(req, timeout=25) as response:
        data = json.loads(response.read().decode('utf-8'))
    if data.get('status') != 1 or not isinstance(data.get('product'), dict):
        return None
    p = data['product']
    en = clean_name(p.get('product_name_en') or p.get('product_name') or p.get('product_name_ar'))
    if not en:
        return None
    ar = clean_name(p.get('product_name_ar') or p.get('product_name') or en)
    brand = clean_name(p.get('brands'))
    if brand and brand.lower() not in en.lower():
        en = f'{brand} {en}'[:100]
        if ar == clean_name(p.get('product_name_en') or p.get('product_name')):
            ar = f'{brand} {ar}'[:100]
    return {'en': en, 'ar': ar, 'quantity': clean_name(p.get('quantity')), 'product': p}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--limit', type=int, default=0, help='only process first N barcodes (for a quick test)')
    ap.add_argument('--delay', type=float, default=4.2, help='seconds between uncached API requests (default respects 15/min limit)')
    ap.add_argument('--force', action='store_true', help='redo cached barcode lookups')
    args = ap.parse_args()
    ASSETS.mkdir(parents=True, exist_ok=True)
    codes = sorted(p.stem for p in IMAGES.glob('*.jpg') if p.stem.isdigit())
    if args.limit:
        codes = codes[:args.limit]
    cache = {}
    if CACHE.exists() and not args.force:
        try: cache = json.loads(CACHE.read_text(encoding='utf-8'))
        except Exception: cache = {}
    rows, found, missing = [], 0, 0
    for i, code in enumerate(codes, 1):
        if code not in cache:
            try:
                cache[code] = lookup(code)
            except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
                print(f'[{i}/{len(codes)}] {code}: temporary lookup error: {exc}; will retry next run')
                continue
            CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding='utf-8')
            time.sleep(max(0, args.delay))
        item = cache.get(code)
        if not item:
            missing += 1
            continue
        found += 1
        cat, sub = category_for(item['product'])
        unit = item['quantity'] or '1 pc'
        # Open Food Facts does not provide a reliable Egyptian retail price.
        # Zero is deliberate: do not fabricate a selling price.
        rows.append([code, cat, sub, item['en'], item['ar'], 0, 0, unit, 45, 0, 1, f'assets/products/{code}.jpg'])
        if i % 10 == 0 or i == len(codes):
            print(f'[{i}/{len(codes)}] identified: {found}; not found: {missing}')
    if not rows:
        print('No identified products yet. Check internet/API access and run again; cached results are retained.')
        return
    original = json.loads(CATALOG.read_text(encoding='utf-8'))
    original['v'] = 3
    original['products'] = rows
    CATALOG.write_text(json.dumps(original, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    print(f'\nDone: {len(rows)} identified products written to {CATALOG}')
    print('Images are bundled locally. The Flutter app does not call Open Food Facts at runtime.')
    print('NOTE: prices are 0 EGP because the lookup source does not provide Egyptian store prices; set prices before accepting real orders.')
    print('Open Food Facts data is ODbL; review attribution/share-alike terms before distributing the catalogue.')

if __name__ == '__main__':
    main()
