#!/usr/bin/env python3
"""
Cova Mart product image importer - Talabat Mart public store pages.

Starts from the public Talabat Mart Masaken El Rehab store URL, discovers
public category pages, reads product cards rendered by a normal Chromium
browser, and downloads only high-confidence name matches.

It does not log in, bypass challenges, evade access controls, or use hidden
/private endpoints. The current Cova Mart archive contains 400 catalogue rows;
this importer prioritizes those rows and skips uncertain product/pack-size matches.
If Talabat blocks access or requires an unavailable
delivery-area selection, stop and use an authorized catalog/image export.
"""
import argparse
import asyncio
import csv
import difflib
import json
import re
import shutil
import sys
from io import BytesIO
from pathlib import Path
from urllib.parse import urljoin, urlparse

from PIL import Image, ImageOps
from playwright.async_api import async_playwright

DEFAULT_STORE = (
    "https://www.talabat.com/egypt/grocery/801350/"
    "masaken-el-rehab?aid=6963"
)
BASE_HOST = "www.talabat.com"
MAX_IMAGE_BYTES = 12 * 1024 * 1024
IMAGE_SIZE = (512, 512)
MIN_MATCH = 0.92

def norm(value):
    """Normalize words while preserving brand and product identity."""
    value = str(value or "").lower().replace("&", " and ")
    value = re.sub(r"\b(?:kg|g|gm|gram|grams|ml|l|litre|liter|pack|pcs|piece)\b", " ", value)
    return " ".join(re.sub(r"[^a-z0-9]+", " ", value).split())

def size_tokens(value):
    value = str(value or "").lower().replace(",", ".")
    return re.findall(r"\b\d+(?:\.\d+)?\s*(?:kg|g|gm|ml|l|litre|liter)\b", value)

def safe_url(url):
    try:
        p = urlparse(url)
        return p.scheme == "https" and p.netloc.lower() == BASE_HOST
    except Exception:
        return False

def get_image_url(img):
    for key in ("src", "data-src", "data-original", "srcset"):
        value = img.get(key)
        if value:
            if key == "srcset":
                value = value.split(",")[0].strip().split(" ")[0]
            return value
    return ""

async def scroll_page(page):
    # Normal page scrolling to trigger lazy-loaded public product cards.
    for _ in range(5):
        await page.evaluate("window.scrollBy(0, Math.max(500, window.innerHeight))")
        await page.wait_for_timeout(500)
    await page.evaluate("window.scrollTo(0, 0)")
    await page.wait_for_timeout(300)

async def extract_category_links(page, store_url):
    prefix = "/egypt/grocery/801350/masaken-el-rehab"
    links = await page.locator("a[href]").evaluate_all(
        "(els) => els.map(a => ({href:a.href, text:(a.innerText||a.getAttribute('aria-label')||'').trim()}))"
    )
    found = {}
    for item in links:
        href = item.get("href", "")
        if prefix in href and "/product/" not in href and safe_url(href):
            found[href.split("#")[0]] = item.get("text", "")
    found[store_url] = "Store home"
    return list(found.items())

async def extract_products(page, page_url):
    # Locate public product links, then inspect their nearby card for a title/image.
    links = await page.locator('a[href*="/product/"]').evaluate_all("""
    (els) => els.map(a => {
      let n = a;
      for (let i=0; i<7 && n; i++, n=n.parentElement) {
        const img = n.querySelector('img');
        const text = (n.innerText || a.innerText || '').trim();
        if (img && text) {
          return {
            href: a.href,
            anchorText: (a.innerText || a.getAttribute('aria-label') || '').trim(),
            cardText: text.slice(0, 500),
            image: img.currentSrc || img.src || img.getAttribute('data-src') || '',
            alt: img.alt || ''
          };
        }
      }
      return {
        href: a.href,
        anchorText: (a.innerText || a.getAttribute('aria-label') || '').trim(),
        cardText: (a.innerText || '').trim(),
        image: '',
        alt: ''
      };
    })
    """)
    results = []
    seen = set()
    for x in links:
        href = x.get("href", "")
        if not href or href in seen:
            continue
        seen.add(href)
        image = urljoin(page_url, x.get("image") or "")
        if not safe_url(image):
            # CDN image hosts may differ; only accept HTTPS image URLs found in
            # the rendered page, not constructed URLs.
            if not image.startswith("https://"):
                image = ""
        title = x.get("anchorText") or x.get("alt") or ""
        if not title:
            lines = [s.strip() for s in (x.get("cardText") or "").splitlines() if s.strip()]
            title = max(lines, key=len) if lines else ""
        results.append({
            "title": title[:250],
            "card_text": x.get("cardText", ""),
            "product_url": href,
            "image_url": image,
            "category_url": page_url,
        })
    # Also capture image/card candidates even if Talabat uses a non-product anchor.
    return results

def choose_match(candidate_title, catalog_names):
    """Return only a strong, unambiguous name match; ambiguous titles are skipped."""
    target = norm(candidate_title)
    if not target:
        return None, 0.0
    scored = []
    target_tokens = set(target.split())
    for name in catalog_names:
        source = norm(name)
        if not source:
            continue
        source_tokens = set(source.split())
        overlap = len(target_tokens & source_tokens) / max(1, len(source_tokens))
        ratio = difflib.SequenceMatcher(None, target, source).ratio()
        score = max(ratio, overlap * 0.96)
        if source == target:
            score = 1.0
        scored.append((score, name))
    scored.sort(reverse=True)
    if not scored or scored[0][0] < MIN_MATCH:
        return None, scored[0][0] if scored else 0.0
    if len(scored) > 1 and scored[0][0] - scored[1][0] < 0.035 and norm(scored[0][1]) != norm(scored[1][1]):
        return None, scored[0][0]
    return scored[0][1], scored[0][0]

async def save_image(page, url, destination):
    if not url.startswith("https://"):
        raise ValueError("No HTTPS image URL was exposed by the public product card.")
    response = await page.request.get(url, timeout=30000)
    if not response.ok:
        raise RuntimeError(f"Image request returned HTTP {response.status}")
    content_type = (response.headers.get("content-type") or "").lower()
    if not content_type.startswith("image/"):
        raise ValueError(f"URL did not return an image (content-type: {content_type or 'unknown'}).")
    body = await response.body()
    if not body or len(body) > MAX_IMAGE_BYTES:
        raise ValueError("Image is empty or larger than 12 MB.")
    with Image.open(BytesIO(body)) as original:
        if original.width < 250 or original.height < 250:
            raise ValueError(f"Image is too small ({original.width}x{original.height}); skipped.")
        if original.width / max(1, original.height) > 2.5 or original.height / max(1, original.width) > 2.5:
            raise ValueError("Image aspect ratio is unsuitable for a product card; skipped.")
        image = ImageOps.exif_transpose(original).convert("RGB")
        image.thumbnail(IMAGE_SIZE, Image.Resampling.LANCZOS)
        canvas = Image.new("RGB", IMAGE_SIZE, "white")
        canvas.paste(image, ((512-image.width)//2, (512-image.height)//2))
        destination.parent.mkdir(parents=True, exist_ok=True)
        canvas.save(destination, "JPEG", quality=88, optimize=True)

async def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--store-url", default=DEFAULT_STORE)
    ap.add_argument("--catalog", default="assets/data/catalog.json")
    ap.add_argument("--assets-dir", default="assets/products")
    ap.add_argument("--cache", default="tools/talabat_mart_cache.json")
    ap.add_argument("--report", default="tools/talabat_mart_image_report.csv")
    ap.add_argument("--max-pages", type=int, default=100)
    ap.add_argument("--limit", type=int, default=0, help="Process only first N unique catalog identities")
    ap.add_argument("--min-match", type=float, default=MIN_MATCH)
    ap.add_argument("--headful", action="store_true", help="Show Chromium while pages load")
    args = ap.parse_args()

    if not safe_url(args.store_url):
        raise ValueError("Store URL must be an HTTPS Talabat Egypt page.")
    catalog = json.loads(Path(args.catalog).read_text(encoding="utf-8-sig"))
    rows = catalog.get("products")
    if not isinstance(rows, list):
        raise ValueError("Catalog must contain a top-level products array.")

    groups = {}
    for row in rows:
        if not isinstance(row, list) or len(row) < 11:
            raise ValueError(f"Unexpected catalog row: {row!r}")
        pid, category, subcategory, name = map(str, row[:4])
        unit = str(row[7] or "").strip()
        key = (category, subcategory, norm(name), unit)
        groups.setdefault(key, []).append((pid, name))
    identities = list(groups.items())
    if args.limit:
        identities = identities[:args.limit]
    catalog_names = list(dict.fromkeys(v[0][1] for _, v in identities))
    by_name = {}
    for key, variants in identities:
        by_name.setdefault(norm(variants[0][1]), []).append((key, variants))

    cache_path = Path(args.cache)
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    cache = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else {}
    assets_dir = Path(args.assets_dir)
    assets_dir.mkdir(parents=True, exist_ok=True)

    candidates = []
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=not args.headful)
        context = await browser.new_context(
            locale="en-EG",
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/128 Safari/537.36",
            viewport={"width": 1440, "height": 1000},
        )
        page = await context.new_page()
        print("Opening Talabat Mart public store page...")
        response = await page.goto(args.store_url, wait_until="domcontentloaded", timeout=60000)
        await page.wait_for_timeout(2500)
        if response and response.status >= 400:
            raise RuntimeError(f"Talabat store page returned HTTP {response.status}")
        if "captcha" in (await page.title()).lower() or "access denied" in (await page.title()).lower():
            raise RuntimeError("Talabat did not provide the public page. No access-control bypass will be attempted.")
        category_links = await extract_category_links(page, args.store_url)
        category_links = category_links[:max(1, args.max_pages)]
        print(f"Discovered {len(category_links)} public store/category pages.")
        for i, (url, label) in enumerate(category_links, 1):
            try:
                if page.url != url:
                    resp = await page.goto(url, wait_until="domcontentloaded", timeout=45000)
                    if resp and resp.status >= 400:
                        print(f"[{i}/{len(category_links)}] Skip HTTP {resp.status}: {label or url}")
                        continue
                await page.wait_for_timeout(1200)
                await scroll_page(page)
                items = await extract_products(page, page.url)
                candidates.extend(items)
                print(f"[{i}/{len(category_links)}] {label or url}: {len(items)} product cards")
            except Exception as exc:
                print(f"[{i}/{len(category_links)}] PAGE ERROR {url}: {exc}")
        await browser.close()

    # De-duplicate by product URL; keep candidates that expose an image.
    unique = {}
    for item in candidates:
        if item["product_url"] not in unique or (not unique[item["product_url"]].get("image_url") and item.get("image_url")):
            unique[item["product_url"]] = item
    candidates = list(unique.values())
    print(f"Total distinct public product cards collected: {len(candidates)}")

    report = []
    matched_count = 0
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        for i, item in enumerate(candidates, 1):
            title = item["title"]
            match_name, score = choose_match(title, catalog_names)
            if not match_name:
                report.append([title, "", f"{score:.3f}", "NO_CONFIDENT_MATCH", item["product_url"], item["image_url"]])
                continue
            possible = by_name.get(norm(match_name), [])
            # If the catalogue has the same product name in multiple pack sizes,
            # require the Talabat card title to expose a matching size. Never
            # copy one pack-size image onto another size.
            if len(possible) > 1:
                title_sizes = set(size_tokens(title))
                sized = [(k, v) for k, v in possible if size_tokens(k[3]) and set(size_tokens(k[3])).issubset(title_sizes)]
                if len(sized) != 1:
                    report.append([title, match_name, f"{score:.3f}", "AMBIGUOUS_PACK_SIZE_REVIEW", item["product_url"], item["image_url"]])
                    continue
                key, variants = sized[0]
            else:
                key, variants = possible[0]
            cache_key = "|".join(key)
            if cache.get(cache_key, {}).get("status") == "matched":
                report.append([title, match_name, f"{score:.3f}", "ALREADY_IMPORTED", item["product_url"], item["image_url"]])
                continue
            if not item["image_url"]:
                report.append([title, match_name, f"{score:.3f}", "NO_IMAGE_URL", item["product_url"], ""])
                continue
            try:
                first_id = variants[0][0]
                destination = assets_dir / f"{first_id}.jpg"
                if not destination.exists():
                    await save_image(page, item["image_url"], destination)
                for pid, _ in variants:
                    target = assets_dir / f"{pid}.jpg"
                    if target != destination and not target.exists():
                        shutil.copyfile(destination, target)
                cache[cache_key] = {
                    "status": "matched",
                    "source": "Talabat Mart public page",
                    "source_title": title,
                    "product_url": item["product_url"],
                    "image_url": item["image_url"],
                    "match_score": round(score, 4),
                    "saved_files": [f"{pid}.jpg" for pid, _ in variants],
                }
                cache_path.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")
                matched_count += 1
                status = "MATCHED"
            except Exception as exc:
                status = "DOWNLOAD_ERROR: " + str(exc)
            report.append([title, match_name, f"{score:.3f}", status, item["product_url"], item["image_url"]])
            print(f"[{i}/{len(candidates)}] {status}: {title} -> {match_name}")

        await browser.close()

    report_path = Path(args.report)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    with report_path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["talabat_product_title", "catalog_match", "match_score", "status", "product_url", "image_url"])
        writer.writerows(report)
    print("\\nTalabat Mart import finished.")
    print(f"Catalog identities: {len(identities)}")
    print(f"Talabat product cards collected: {len(candidates)}")
    print(f"New catalog identities imported: {matched_count}")
    print(f"Report: {report_path}")
    print("Unmatched products were left unchanged. Review the CSV before publishing.")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\\nStopped. Completed downloads are saved; rerun to continue.")
        sys.exit(130)
