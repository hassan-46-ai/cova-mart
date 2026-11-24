"""Builds cova.db for the API.

    python load_data.py --demo 5000                 # generic demo products (to test paging)
    python load_data.py your_products.csv           # YOUR products (columns: see ../tools/products_template.csv)

CSV columns: sku, category, sub, name_en, name_ar, price, old_price, unit, barcode, brand, image,
             in_stock, rating, reviews.   `image` = https URL, or a file name inside server/images/.
"""
import argparse
import csv
import sqlite3
import sys
from pathlib import Path

from common import DB_PATH, normalize

TOOLS = Path(__file__).resolve().parent.parent / "tools"
sys.path.insert(0, str(TOOLS))

SCHEMA = """
DROP TABLE IF EXISTS products;
CREATE TABLE products (
  id TEXT PRIMARY KEY, category TEXT, sub TEXT, name_en TEXT, name_ar TEXT,
  price REAL, old_price REAL, discount_pct REAL, unit TEXT, rating REAL, reviews INTEGER,
  in_stock INTEGER, image_url TEXT, barcode TEXT, brand TEXT, search_text TEXT, is_dup INTEGER DEFAULT 0
);
CREATE INDEX ix_cat ON products(category, sub);
CREATE INDEX ix_price ON products(price);
CREATE INDEX ix_deal ON products(old_price, price);
"""


def num(v, default=0.0):
    try:
        return float(str(v).replace(",", ".").strip())
    except ValueError:
        return default


def rows_from_csv(path):
    from catalog_meta import CATEGORIES, SUBS, h
    cats = {c[0] for c in CATEGORIES}
    out, skipped = [], 0
    with open(path, encoding="utf-8-sig", newline="") as f:
        for n, r in enumerate(csv.DictReader(f), start=2):
            r = {k.strip().lower(): (v or "").strip() for k, v in r.items() if k}
            cat = r.get("category", "")
            if cat not in cats or not r.get("name_en") or not r.get("price"):
                skipped += 1
                continue
            sub = r.get("sub") or SUBS[cat][0][0]
            if sub not in {s[0] for s in SUBS[cat]}:
                sub = SUBS[cat][0][0]
            k = h(r.get("sku") or r["name_en"])
            price, old = num(r["price"]), num(r.get("old_price"))
            out.append({
                "id": (r.get("sku") or r.get("id") or f"p{len(out) + 1:06d}").replace(" ", "-"),
                "cat": cat, "sub": sub, "en": r["name_en"], "ar": r.get("name_ar") or r["name_en"],
                "price": price, "old": old if old > price else 0, "unit": r.get("unit") or "1 pc",
                "rating": min(5, max(3, num(r.get("rating"), 3.9 + (k % 11) / 10))),
                "reviews": int(num(r.get("reviews"), 12 + (k >> 8) % 470)),
                "stock": r.get("in_stock", "1") not in ("0", "false", "no"),
                "image": r.get("image", ""), "barcode": r.get("barcode", ""), "brand": r.get("brand", ""),
            })
    if skipped:
        print(f"{skipped} rows skipped (need a valid category, name_en and a PRICE). Fill the price column to include them.")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv", nargs="?")
    ap.add_argument("--demo", type=int, help="generate N generic demo products instead of a CSV")
    args = ap.parse_args()
    if args.demo:
        from build_catalog import demo_rows
        rows = demo_rows(args.demo)
    elif args.csv:
        rows = rows_from_csv(args.csv)
    else:
        sys.exit("Give a CSV file or --demo N")

    db = sqlite3.connect(DB_PATH)
    db.executescript(SCHEMA)
    db.executemany(
        "INSERT INTO products (id, category, sub, name_en, name_ar, price, old_price, discount_pct, unit, rating, reviews,"
        " in_stock, image_url, barcode, brand, search_text) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        [(r["id"], r["cat"], r["sub"], r["en"], r["ar"], r["price"], r.get("old") or 0,
          ((r["old"] - r["price"]) / r["old"] * 100) if r.get("old") else 0, r["unit"], r["rating"], r["reviews"],
          1 if r.get("stock", True) else 0, r.get("image") or None, r.get("barcode", ""), r.get("brand", ""),
          normalize(f"{r['en']} {r['ar']} {r.get('brand', '')} {r.get('barcode', '')}")) for r in rows],
    )
    db.commit()
    print(f"{len(rows)} products -> {DB_PATH}")


if __name__ == "__main__":
    main()
