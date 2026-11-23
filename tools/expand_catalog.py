#!/usr/bin/env python3
"""Expand Cova Mart's offline catalogue to 1,500+ products using Open Food Facts.

Run from project root: python tools/expand_catalog.py
The script searches Egypt first, then broadens to the global database if needed.
Only records with a downloadable product-front image are included. Prices are
LOCAL TEST ESTIMATES, not verified shop prices. The app itself remains offline.
"""
from __future__ import annotations
import argparse, json, re, time, urllib.parse, urllib.request, urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / 'assets/data/catalog.json'
ASSETS = ROOT / 'assets/products'
CACHE = ROOT / 'tools/off_search_cache.json'
UA = 'CovaMartOfflineCatalog/2.0 (offline catalogue builder; contact: catalog-import@example.invalid)'
FIELDS = 'code,product_name,product_name_en,product_name_ar,brands,quantity,categories,categories_tags,image_front_url,image_url'
SEARCH = 'https://world.openfoodfacts.org/cgi/search.pl?'

# Existing Cova category/subcategory IDs.
RULES = [
 ('care','hair',['shampoo','conditioner','hair','شامبو']),('care','body',['soap','body wash','shower','صابون']),
 ('care','oral',['toothpaste','toothbrush','mouthwash','معجون']),('care','skin',['skin','face cream','sunscreen','moistur','cream']),
 ('care','deo',['deodorant','antiperspirant']),('care','hygiene',['baby','diaper','sanitary','tissue','حفاض']),
 ('home','laundry',['laundry','detergent','fabric softener','washing']),('home','dish',['dishwash','dish soap']),
 ('home','clean',['cleaner','bleach','disinfect','cleaning']),('home','paper',['paper towel','toilet paper','napkin']),
 ('frozen','ice',['ice cream','gelato']),('frozen','seafood',['fish','shrimp','seafood']),('frozen','meat',['chicken','beef','meat','sausage','burger']),
 ('frozen','veg',['frozen vegetable','frozen potato','frozen peas']),('frozen','ready',['frozen meal','pizza','ready meal']),
 ('dairy','milk',['milk','حليب','لبن']),('dairy','yogurt',['yogurt','yoghurt','laban','زبادي']),('dairy','cheese',['cheese','جبن']),
 ('dairy','butter',['butter','cream','ghee','زبدة','سمن']),('dairy','eggs',['egg','بيض']),
 ('bakery','bread',['bread','loaf','خبز','عيش']),('bakery','toast',['toast','bun']),('bakery','cake',['cake','biscuit cake','كعك']),
 ('bakery','pastry',['pastry','croissant','pie']),('coffee','coffee',['coffee','espresso','قهوة']),('coffee','tea',['tea','شاي']),
 ('coffee','herbal',['herbal tea','infusion']),('drinks','water',['water','مياه']),('drinks','soda',['soda','cola','carbonated','soft drink']),
 ('drinks','juice',['juice','nectar','عصير']),('drinks','energy',['energy drink','sports drink']),
 ('snacks','chips',['chips','crisps','snack']),('snacks','nuts',['nuts','peanut','almond','pistachio']),
 ('snacks','choc',['chocolate','cocoa','شوكولاتة']),('snacks','biscuit',['biscuit','cookie','wafer','بسكويت']),
 ('snacks','candy',['candy','gum','sweet']),('pantry','rice',['rice','grain','lentil','beans','عدس','أرز']),
 ('pantry','pasta',['pasta','noodle','spaghetti','مكرونة']),('pantry','oil',['oil','sugar','flour','salt','زيت','سكر']),
 ('pantry','canned',['canned','tuna','sardine','tomato paste','معلب']),('pantry','spices',['spice','pepper','cumin','cinnamon']),
 ('pantry','sauces',['sauce','ketchup','mayonnaise','mustard','vinegar']),('pantry','spreads',['jam','honey','cereal','spread']),
 ('produce','fruit',['fruit','apple','banana','orange','mango']),('produce','veg',['vegetable','tomato','potato','onion','cucumber']),
 ('produce','herbs',['herb','parsley','mint','basil']),('produce','dried',['date','raisin','dried fruit']),
]
# Search terms help broaden the candidate pool while keeping grocery relevance.
TERMS = ['grocery','milk','cheese','yogurt','butter','bread','rice','pasta','oil','sugar','flour','cereal','biscuits','cookies','chocolate','chips','snacks','juice','water','soft drink','coffee','tea','canned food','tuna','sauce','spices','frozen food','ice cream','chicken','fish','shampoo','soap','toothpaste','detergent','cleaner','tissue','baby food','diapers','nuts','jam','honey','tomato paste']

def clean(v): return re.sub(r'\s+',' ',str(v or '')).strip()[:110]
def category(p):
    h=' '.join(str(p.get(k) or '') for k in ('categories','product_name','product_name_en','product_name_ar','brands')).lower()
    h += ' ' + ' '.join(p.get('categories_tags') or []).lower().replace('-',' ')
    for c,s,words in RULES:
        if any(w in h for w in words): return c,s
    return 'pantry','spreads'
def price_estimate(cat, sub, quantity):
    """Rough Egyptian test price. Not a quote or verified retailer price."""
    q=(quantity or '').lower().replace(',','.')
    m=re.search(r'(\d+(?:\.\d+)?)\s*(kg|g|l|ml)',q)
    amount=float(m.group(1)) if m else 1.0
    unit=m.group(2) if m else ''
    factors={'produce':(35,18),'dairy':(55,22),'bakery':(35,15),'coffee':(150,40),'drinks':(30,12),'snacks':(55,20),'pantry':(65,20),'care':(100,35),'home':(95,35),'frozen':(120,40)}
    base,step=factors.get(cat,(60,20))
    if unit in ('g','ml'): amount=max(.15,amount/1000)
    elif unit in ('kg','l'): amount=max(.15,amount)
    else: amount=1
    # Scale gently by pack size; category base is a typical small pack estimate.
    val=base + step*min(5,max(0,amount-1))
    if sub in ('coffee','skin','hair','frozen'): val *= 1.35
    return round(max(5,val)/5)*5

def fetch_page(term, page, egypt_only, page_size=100):
    params={'action':'process','json':1,'page_size':page_size,'page':page,'search_terms':term,'fields':FIELDS,'sort_by':'popularity_key'}
    if egypt_only:
        params.update({'tagtype_0':'countries','tag_contains_0':'contains','tag_0':'Egypt'})
    url=SEARCH+urllib.parse.urlencode(params)
    req=urllib.request.Request(url,headers={'User-Agent':UA,'Accept':'application/json'})
    with urllib.request.urlopen(req,timeout=40) as r: return json.loads(r.read().decode('utf-8'))

def download_image(url, code):
    if not url: return None
    try:
        # Reuse a local barcode image when available.
        for ext in ('.jpg','.jpeg','.png','.webp'):
            existing=ASSETS/(code+ext)
            if existing.exists() and existing.stat().st_size>1500:
                return 'assets/products/'+existing.name
        req=urllib.request.Request(url,headers={'User-Agent':UA})
        with urllib.request.urlopen(req,timeout=35) as r: data=r.read()
        if len(data)<1500: return None
        if data.startswith(b'\xff\xd8'): ext='.jpg'
        elif data.startswith(b'\x89PNG\r\n\x1a\n'): ext='.png'
        elif data[:4]==b'RIFF' and data[8:12]==b'WEBP': ext='.webp'
        else: return None
        path=ASSETS/(code+ext)
        path.write_bytes(data)
        return 'assets/products/'+path.name
    except Exception: return None

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--target',type=int,default=1500)
    ap.add_argument('--delay',type=float,default=6.5,help='pause between search requests')
    ap.add_argument('--global-fallback',action='store_true',default=True,help='search worldwide after Egypt-only results')
    args=ap.parse_args()
    ASSETS.mkdir(parents=True,exist_ok=True)
    original=json.loads(CATALOG.read_text(encoding='utf-8'))
    # Keep all already identified records and avoid duplicates by barcode/id.
    # Discard the old generic demo catalogue. Keep only genuine barcode records
    # with bundled image paths (the user's previously imported 284 remain).
    rows=[r for r in original.get('products',[]) if len(r)>11 and str(r[0]).isdigit() and str(r[11]).startswith('assets/products/')]
    for r in rows:
        if not (isinstance(r[5],(int,float)) and r[5]>0):
            r[5]=price_estimate(str(r[1]),str(r[2]),str(r[7]))
        r[6]=0
    seen={str(r[0]) for r in rows}
    cache={}
    if CACHE.exists():
        try: cache=json.loads(CACHE.read_text(encoding='utf-8'))
        except Exception: pass
    added=0; image_fail=0; request_count=0
    for egypt_only in ([True,False] if args.global_fallback else [True]):
      for term in TERMS:
        if len(rows)>=args.target: break
        for page in (1,2,3):
          key=f'{"eg" if egypt_only else "world"}:{term}:{page}'
          if key in cache: products=cache[key]
          else:
            try:
              data=fetch_page(term,page,egypt_only)
              products=data.get('products') or []
              cache[key]=products
              CACHE.write_text(json.dumps(cache,ensure_ascii=False),encoding='utf-8')
              request_count+=1; time.sleep(max(0,args.delay))
            except (urllib.error.URLError,TimeoutError,json.JSONDecodeError) as e:
              print(f'Warning: search failed for {term} page {page}: {e}'); continue
          for p in products:
            code=clean(p.get('code'))
            if not code or not code.isdigit() or code in seen: continue
            en=clean(p.get('product_name_en') or p.get('product_name'))
            ar=clean(p.get('product_name_ar')) or en
            if len(en)<2: continue
            brand=clean(p.get('brands'))
            if brand and brand.lower() not in en.lower(): en=(brand+' '+en)[:110]
            image_url=p.get('image_front_url') or p.get('image_url')
            image=download_image(image_url,code)
            if not image:
              image_fail+=1; continue
            cat,sub=category(p); quantity=clean(p.get('quantity')) or '1 pc'
            price=price_estimate(cat,sub,quantity)
            rows.append([code,cat,sub,en,ar,price,0,quantity,45,0,1,image])
            seen.add(code); added+=1
            if len(rows)>=args.target: break
          if len(rows)>=args.target: break
        if len(rows)>=args.target: break
      if len(rows)>=args.target: break
    original['v']=3; original['products']=rows
    CATALOG.write_text(json.dumps(original,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    print(f'Catalogue now contains {len(rows)} products ({added} added this run).')
    print(f'Image download failures: {image_fail}. Search requests this run: {request_count}.')
    if len(rows)<args.target:
      print(f'WARNING: target {args.target} not reached. Run again later; cached search pages are retained, or try --target {args.target+500}.')
    print('IMPORTANT: newly assigned prices are rough EGP test estimates, not verified Cova Mart selling prices.')
    print('The app uses bundled JSON and images offline after this script finishes.')
    print('Review Open Food Facts ODbL attribution/share-alike terms before distributing the imported database.')

if __name__=='__main__': main()
