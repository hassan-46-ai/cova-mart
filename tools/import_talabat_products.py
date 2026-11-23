#!/usr/bin/env python3
"""Import product names/prices/categories from visible public Talabat Mart pages.

Safe by default: writes a review CSV and JSON preview. Use --apply to append
approved-looking records to assets/data/catalog.json. No image downloading.
"""
import argparse, asyncio, csv, hashlib, json, re, sys
from pathlib import Path
from urllib.parse import urlparse
from playwright.async_api import async_playwright

DEFAULT_STORE = "https://www.talabat.com/egypt/grocery/801350/masaken-el-rehab?aid=6963"
HOST = "www.talabat.com"
CATEGORIES = {
    "produce": ["fruit", "vegetable", "produce", "fresh", "fruits", "vegetables", "خضار", "فاكهة"],
    "dairy": ["dairy", "milk", "cheese", "yogurt", "eggs", "ألبان", "جبن", "بيض"],
    "bakery": ["bakery", "bread", "toast", "عيش", "مخبوزات"],
    "coffee": ["coffee", "tea", "قهوة", "شاي"],
    "drinks": ["drink", "beverage", "water", "juice", "مشروبات", "مياه", "عصائر"],
    "snacks": ["snack", "chips", "chocolate", "biscuit", "شيبسي", "شوكولاتة", "بسكويت"],
    "pantry": ["grocery", "pantry", "rice", "pasta", "oil", "sauce", "بقالة", "أرز", "مكرونة"],
    "frozen": ["frozen", "ice cream", "مجمد", "آيس كريم"],
    "care": ["personal care", "beauty", "shampoo", "care", "عناية", "شامبو"],
    "home": ["home", "cleaning", "detergent", "منظفات", "منزل"],
}
SUB_DEFAULT = {"produce":"fruit","dairy":"milk","bakery":"bread","coffee":"coffee","drinks":"water","snacks":"chips","pantry":"rice","frozen":"ready","care":"body","home":"clean"}
PROMO = re.compile(r"^(save\s*\d+%?|\d+%\s*off|only\s*\d+\s*items?.*|egp\s*[\d,.]+|[\d,.]+\s*egp|out of stock|add to cart|new)$", re.I)
PRICE = re.compile(r"(?:EGP\s*)?([0-9]+(?:[,.][0-9]{1,2})?)\s*(?:EGP|جنيه)?", re.I)

def clean_lines(text):
    out=[]
    for line in (text or '').splitlines():
        s=' '.join(line.split()).strip()
        if not s or PROMO.match(s): continue
        if re.search(r"\b(save|only\s+\d+|out of stock|add to cart)\b", s, re.I): continue
        out.append(s)
    return out

def parse_price(text):
    # Require an explicit currency marker. Do not mistake pack sizes (500 g),
    # counts, ratings, or dimensions for a price.
    pattern = re.compile(r"(?:EGP|جنيه)\s*([0-9]+(?:[,.][0-9]{1,2})?)|([0-9]+(?:[,.][0-9]{1,2})?)\s*(?:EGP|جنيه)", re.I)
    vals=[]
    for m in pattern.finditer(text or ''):
        raw=(m.group(1) or m.group(2) or '').replace(',','.')
        try:
            v=float(raw)
            if 0.5 <= v <= 100000: vals.append(v)
        except ValueError: pass
    return vals[-1] if vals else None

def category_for(label, url, title):
    hay=' '.join([label or '', url or '', title or '']).lower()
    for cat, terms in CATEGORIES.items():
        if any(t.lower() in hay for t in terms): return cat
    return 'pantry'

def slug_id(title, url):
    key=(title+'|'+url).encode('utf-8')
    return 'tb'+hashlib.sha1(key).hexdigest()[:10]

def valid_store(url):
    p=urlparse(url)
    return p.scheme=='https' and p.netloc.lower()==HOST and '/egypt/grocery/' in p.path

async def scroll(page):
    # Normal scrolling only; no challenge or access-control bypass.
    for _ in range(8):
        await page.evaluate('window.scrollBy(0, Math.max(500, window.innerHeight))')
        await page.wait_for_timeout(450)
    await page.evaluate('window.scrollTo(0,0)')

async def category_pages(page, store_url, max_pages):
    links=await page.locator('a[href]').evaluate_all("els=>els.map(a=>({href:a.href,text:(a.innerText||a.getAttribute('aria-label')||'').trim()}))")
    found={store_url:'Store home'}
    base='/egypt/grocery/801350/masaken-el-rehab'
    for x in links:
        u=x.get('href','')
        if base in u and '/product/' not in u and valid_store(u): found[u.split('#')[0]]=x.get('text','')
    return list(found.items())[:max_pages]

async def extract_cards(page, page_url, page_label):
    raw=await page.locator('a[href*="/product/"]').evaluate_all("""
    els=>els.map(a=>{let n=a; for(let i=0;i<8&&n;i++,n=n.parentElement){
      const t=(n.innerText||'').trim(); const imgs=n.querySelectorAll('img');
      if(t && (imgs.length || t.length>8)) return {href:a.href, text:t.slice(0,700), alt:Array.from(imgs).map(x=>x.alt||'').filter(Boolean).join(' ')};
    } return {href:a.href,text:(a.innerText||'').trim(),alt:''};})
    """)
    rows=[]; seen=set()
    for x in raw:
        url=x.get('href','')
        if not url or url in seen: continue
        seen.add(url)
        lines=clean_lines(x.get('text',''))
        # Prefer image alt when it looks like a real product title; otherwise first meaningful card line.
        alt=' '.join((x.get('alt') or '').split())
        title=alt if alt and len(alt)>2 else (lines[0] if lines else '')
        title=re.sub(r'\s+', ' ', title).strip(' •|')
        price=parse_price(x.get('text',''))
        if not title or len(title)<3: continue
        rows.append({'name_en':title[:180], 'price':price, 'category':category_for(page_label,page_url,title),
                     'subcategory':'', 'source_url':url, 'source_page':page_url, 'card_text':x.get('text','')[:700]})
    return rows

async def scrape(args):
    items=[]
    async with async_playwright() as p:
        browser=await p.chromium.launch(headless=not args.headful)
        context=await browser.new_context(locale='en-EG', viewport={'width':1440,'height':1000})
        page=await context.new_page()
        print('Opening public Talabat Mart page...')
        resp=await page.goto(args.store_url,wait_until='domcontentloaded',timeout=60000)
        await page.wait_for_timeout(2500)
        if resp and resp.status>=400: raise RuntimeError(f'Page returned HTTP {resp.status}')
        title=(await page.title()).lower()
        if 'captcha' in title or 'access denied' in title: raise RuntimeError('Talabat did not provide a public page. Stopping; no access-control bypass will be attempted.')
        pages=await category_pages(page,args.store_url,args.max_pages)
        print(f'Found {len(pages)} public store/category pages.')
        for i,(url,label) in enumerate(pages,1):
            try:
                if page.url!=url:
                    r=await page.goto(url,wait_until='domcontentloaded',timeout=45000)
                    if r and r.status>=400: continue
                await page.wait_for_timeout(1000); await scroll(page)
                got=await extract_cards(page,page.url,label)
                items.extend(got); print(f'[{i}/{len(pages)}] {label or url}: {len(got)} products')
            except Exception as e: print(f'[warning] {url}: {e}')
        await browser.close()
    unique={}
    for x in items:
        key=(x['source_url'] or x['name_en']).split('?')[0]
        if key not in unique or (unique[key]['price'] is None and x['price'] is not None): unique[key]=x
    return list(unique.values())

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--store-url',default=DEFAULT_STORE)
    ap.add_argument('--catalog',default='assets/data/catalog.json')
    ap.add_argument('--max-pages',type=int,default=100)
    ap.add_argument('--limit',type=int,default=0,help='Only keep first N unique scraped listings')
    ap.add_argument('--headful',action='store_true')
    ap.add_argument('--apply',action='store_true',help='Append scraped products to catalogue (otherwise preview only)')
    ap.add_argument('--report',default='tools/talabat_products_review.csv')
    ap.add_argument('--preview',default='tools/talabat_products_preview.json')
    args=ap.parse_args()
    if not valid_store(args.store_url): raise ValueError('Use a public HTTPS Talabat Egypt grocery/store URL.')
    items=asyncio.run(scrape(args))
    if args.limit: items=items[:args.limit]
    if not items: sys.exit('No product listings were collected. Check whether the public store page is available.')
    catalog_path=Path(args.catalog)
    catalog=json.loads(catalog_path.read_text(encoding='utf-8-sig'))
    existing=catalog.get('products')
    if not isinstance(existing,list): raise ValueError('Expected catalog.json with top-level products array.')
    known={str(r[0]) for r in existing if isinstance(r,list) and r}
    names={re.sub(r'[^a-z0-9]+',' ',str(r[3]).lower()).strip() for r in existing if isinstance(r,list) and len(r)>3}
    report=[]; additions=[]
    for x in items:
        name=x['name_en']; norm=re.sub(r'[^a-z0-9]+',' ',name.lower()).strip()
        reason=''
        if x['price'] is None: reason='REVIEW_NO_PRICE'
        elif norm in names: reason='SKIP_DUPLICATE_NAME'
        else: reason='READY_TO_REVIEW'
        pid=slug_id(name,x['source_url'])
        while pid in known: pid += 'x'
        row=[pid,x['category'],SUB_DEFAULT[x['category']],name,name,x['price'] or 0,0,'1 pc',45,0,1]
        if reason=='READY_TO_REVIEW': additions.append(row); known.add(pid); names.add(norm)
        report.append({**x,'product_id':pid,'status':reason})
    Path(args.report).parent.mkdir(parents=True,exist_ok=True)
    with open(args.report,'w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=['status','product_id','name_en','price','category','subcategory','source_url','source_page','card_text']); w.writeheader(); w.writerows(report)
    Path(args.preview).parent.mkdir(parents=True,exist_ok=True)
    Path(args.preview).write_text(json.dumps({'count':len(report),'products':report},ensure_ascii=False,indent=2),encoding='utf-8')
    print(f'Collected {len(items)} listings; {len(additions)} ready; {sum(x["status"]=="REVIEW_NO_PRICE" for x in report)} need price review; {sum(x["status"]=="SKIP_DUPLICATE_NAME" for x in report)} duplicate names.')
    print(f'Review: {args.report}\nPreview: {args.preview}')
    if args.apply:
        catalog['products'].extend(additions)
        catalog_path.write_text(json.dumps(catalog,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
        print(f'Appended {len(additions)} products to {catalog_path}.')
    else: print('Preview only. Inspect the CSV, then rerun with --apply to append products.')

if __name__=='__main__': main()
