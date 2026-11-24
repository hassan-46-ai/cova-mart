
#!/usr/bin/env python3

"""
Import existing product images from talabatmartimagereport.csv.

- Uses the correct image_url column from the report.
- Matches products against the existing catalog.json.
- Downloads images into assets/products/{product_id}.jpg.
- Never changes catalog names, prices, or IDs.
- Never downloads Talabat store logos.
"""

import argparse
import asyncio
import csv
import html
import json
import re
import sys
import unicodedata

from difflib import SequenceMatcher
from io import BytesIO
from pathlib import Path
from urllib.parse import urlparse

from PIL import Image, ImageOps
from playwright.async_api import async_playwright


MAX_BYTES = 12 * 1024 * 1024
IMAGE_SIZE = 512

NOISE_WORDS = {
    "save", "only", "items", "item", "stock",
    "egp", "le", "offer", "discount"
}

# ---------------------------------------------------------
# NORMALIZATION
# ---------------------------------------------------------

def normalize(value):
    value = unicodedata.normalize(
        "NFKD", str(value or "")
    ).encode("ascii", "ignore").decode().lower()

    value = value.replace("&", " and ")

    value = re.sub(
        r"\b(kg|kgs|g|gm|gms|gram|grams|ml|ltr|litre|liter|"
        r"pack|pcs|pc|piece|pieces)\b",
        " ",
        value
    )

    value = re.sub(r"\b\d+(?:[.,]\d+)?\b", " ", value)
    value = re.sub(r"[^a-z0-9]+", " ", value)

    return " ".join(
        word for word in value.split()
        if word not in NOISE_WORDS
    )


def clean_product_title(raw):
    """
    Extract the actual product title from a Talabat report cell.

    Handles:
    - HTML <br> tags
    - Promotions
    - Stock messages
    - Prices
    """

    raw = html.unescape(str(raw or ""))

    raw = re.sub(
        r"<br\s*/?>",
        "\n",
        raw,
        flags=re.IGNORECASE
    )

    raw = re.sub(r"<[^>]+>", " ", raw)

    lines = [
        line.strip()
        for line in raw.splitlines()
        if line.strip()
    ]

    valid = []

    for line in lines:
        low = line.lower()

        if re.search(r"\bsave\s+\d+%?", low):
            continue

        if re.search(r"\bonly\s+\d+.*stock", low):
            continue

        if "out of stock" in low:
            continue

        if re.search(r"\begp\b|\ble\b", low):
            continue

        if re.fullmatch(r"[\d,.\s]+", line):
            continue

        valid.append(line)

    if not valid:
        return ""

    # The product name is normally the longest remaining line.
    return max(valid, key=len)


# ---------------------------------------------------------
# MATCHING
# ---------------------------------------------------------

def match_score(talabat_name, catalog_name):
    a = normalize(talabat_name)
    b = normalize(catalog_name)

    if not a or not b:
        return 0.0

    if a == b:
        return 1.0

    ta = set(a.split())
    tb = set(b.split())

    # Exact product-name phrase inside the Talabat title.
    if re.search(
        r"(?<!\w)" + re.escape(b) + r"(?!\w)",
        a
    ):
        return 0.97

    overlap = len(ta & tb) / max(1, len(tb))

    sequence = SequenceMatcher(
        None, a, b
    ).ratio()

    return 0.70 * overlap + 0.30 * sequence


def choose_product(title, products, threshold):
    ranked = []

    for product in products:
        name = product["name_en"] or product["name_ar"]

        score = match_score(title, name)

        if score >= threshold:
            ranked.append((score, product))

    if not ranked:
        return None, 0.0, "NO_CONFIDENT_MATCH"

    ranked.sort(
        key=lambda item: item[0],
        reverse=True
    )

    best_score, best_product = ranked[0]

    # Reject matches that are too close to another product.
    if len(ranked) > 1:
        second_score, second_product = ranked[1]

        first_name = normalize(
            best_product["name_en"] or best_product["name_ar"]
        )

        second_name = normalize(
            second_product["name_en"] or second_product["name_ar"]
        )

        if (
            first_name != second_name
            and best_score - second_score < 0.08
        ):
            return None, best_score, "AMBIGUOUS_MATCH"

    return best_product, best_score, "MATCHED"


# ---------------------------------------------------------
# READ CATALOG
# ---------------------------------------------------------

def load_catalog(path):
    with open(path, encoding="utf-8-sig") as file:
        data = json.load(file)

    rows = data.get("products", []) if isinstance(data, dict) else []

    products = []

    for row in rows:
        if not isinstance(row, list) or len(row) < 8:
            continue

        products.append({
            "id": str(row[0]),
            "category": str(row[1]),
            "subcategory": str(row[2]),
            "name_en": str(row[3] or ""),
            "name_ar": str(row[4] or ""),
            "unit": str(row[7] or "")
        })

    return products


# ---------------------------------------------------------
# READ TALABAT REPORT
# ---------------------------------------------------------

def load_report(path):
    items = []

    with open(
        path,
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        required = {
            "talabat_product_title",
            "image_url"
        }

        if not required.issubset(set(reader.fieldnames or [])):
            raise ValueError(
                "CSV must contain talabat_product_title and image_url columns. "
                f"Found: {reader.fieldnames}"
            )

        for row in reader:
            title = clean_product_title(
                row.get("talabat_product_title", "")
            )

            image_url = html.unescape(
                str(row.get("image_url", "")).strip()
            )

            product_url = str(
                row.get("product_url", "")
            ).strip()

            if not title or not image_url:
                continue

            parsed = urlparse(image_url)

            if parsed.scheme != "https":
                continue

            # Reject store logos and restaurant logos.
            if any(
                word in parsed.path.lower()
                for word in ("tmart_logo", "restaurant")
            ):
                continue

            items.append({
                "title": title,
                "image_url": image_url,
                "product_url": product_url
            })

    return items


# ---------------------------------------------------------
# DOWNLOAD IMAGE
# ---------------------------------------------------------

async def download_image(page, url, destination):
    parsed = urlparse(url)

    if parsed.scheme != "https":
        raise ValueError("Image URL must use HTTPS")

    if any(
        word in parsed.path.lower()
        for word in ("tmart_logo", "restaurant")
    ):
        raise ValueError("Store logo URL rejected")

    response = await page.request.get(
        url,
        timeout=30000
    )

    if not response.ok:
        raise RuntimeError(
            f"HTTP {response.status}"
        )

    body = await response.body()

    if not body or len(body) > MAX_BYTES:
        raise ValueError("Empty or oversized image")

    with Image.open(BytesIO(body)) as image:
        image = ImageOps.exif_transpose(image).convert("RGB")

        if min(image.size) < 100:
            raise ValueError(
                f"Image too small: {image.size}"
            )

        image.thumbnail(
            (IMAGE_SIZE, IMAGE_SIZE),
            Image.Resampling.LANCZOS
        )

        canvas = Image.new(
            "RGB",
            (IMAGE_SIZE, IMAGE_SIZE),
            "white"
        )

        canvas.paste(
            image,
            (
                (IMAGE_SIZE - image.width) // 2,
                (IMAGE_SIZE - image.height) // 2
            )
        )

        destination.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        canvas.save(
            destination,
            "JPEG",
            quality=90,
            optimize=True
        )


# ---------------------------------------------------------
# MAIN
# ---------------------------------------------------------

async def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--catalog",
        default="assets/data/catalog.json"
    )

    parser.add_argument(
        "--source-csv",
        default="tools/talabatmartimagereport.csv"
    )

    parser.add_argument(
        "--assets-dir",
        default="assets/products"
    )

    parser.add_argument(
        "--report",
        default="tools/talabat_import_results.csv"
    )

    parser.add_argument(
        "--limit",
        type=int,
        default=0
    )

    parser.add_argument(
        "--min-match",
        type=float,
        default=0.78
    )

    parser.add_argument(
        "--overwrite",
        action="store_true"
    )

    args = parser.parse_args()

    catalog_path = Path(args.catalog)
    source_path = Path(args.source_csv)
    assets_dir = Path(args.assets_dir)

    if not catalog_path.exists():
        raise SystemExit(
            f"Catalog not found: {catalog_path}"
        )

    if not source_path.exists():
        raise SystemExit(
            f"Talabat report not found: {source_path}\n"
            "Use --source-csv to specify its location."
        )

    products = load_catalog(catalog_path)
    items = load_report(source_path)

    if args.limit:
        items = items[:args.limit]

    if not products:
        raise SystemExit("No compatible catalogue products found.")

    if not items:
        raise SystemExit("No usable image records found in the report.")

    print("Catalogue products:", len(products))
    print("Talabat report records:", len(items))
    print("Starting matching and image downloads...\n")

    used_products = set()
    results = []

    downloaded = 0
    skipped = 0
    failed = 0
    unmatched = 0

    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(
            headless=True
        )

        page = await browser.new_page()

        for index, item in enumerate(items, 1):
            title = item["title"]

            product, score, status = choose_product(
                title,
                products,
                args.min_match
            )

            product_id = ""
            catalog_name = ""

            if not product:
                unmatched += 1

            else:
                product_id = product["id"]
                catalog_name = product["name_en"]

                destination = assets_dir / f"{product_id}.jpg"

                if product_id in used_products:
                    status = "DUPLICATE_CATALOG_MATCH"
                    skipped += 1

                elif destination.exists() and not args.overwrite:
                    status = "EXISTING_IMAGE_KEPT"
                    skipped += 1

                else:
                    try:
                        await download_image(
                            page,
                            item["image_url"],
                            destination
                        )

                        status = "DOWNLOADED"
                        downloaded += 1
                        used_products.add(product_id)

                    except Exception as error:
                        status = "DOWNLOAD_ERROR: " + str(error)
                        failed += 1

            results.append({
                "talabat_title": title,
                "catalog_match": catalog_name,
                "product_id": product_id,
                "match_score": round(score, 3),
                "status": status,
                "product_url": item["product_url"],
                "image_url": item["image_url"]
            })

            print(
                f"[{index}/{len(items)}] "
                f"{status} | {title} | "
                f"{catalog_name} | {score:.3f}"
            )

        await browser.close()

    # Save report.
    report_path = Path(args.report)
    report_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with report_path.open(
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        fields = [
            "talabat_title",
            "catalog_match",
            "product_id",
            "match_score",
            "status",
            "product_url",
            "image_url"
        ]

        writer = csv.DictWriter(
            file,
            fieldnames=fields
        )

        writer.writeheader()
        writer.writerows(results)

    print("\n-----------------------------")
    print("IMPORT FINISHED")
    print("-----------------------------")
    print("Images downloaded:", downloaded)
    print("Existing/duplicate skipped:", skipped)
    print("Unmatched:", unmatched)
    print("Download errors:", failed)
    print("Report:", report_path)
    print("Images folder:", assets_dir.resolve())
    print("Catalogue was NOT modified.")


if __name__ == "__main__":
    try:
        asyncio.run(main())

    except KeyboardInterrupt:
        print("\nImport stopped.")
        sys.exit(130)
