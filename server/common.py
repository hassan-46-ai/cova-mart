"""Database + query logic (no web framework, so it can be tested on its own)."""
import os
import re
import sqlite3
from pathlib import Path

DB_PATH = os.environ.get("COVA_DB", str(Path(__file__).with_name("cova.db")))
MAX_PAGE_SIZE = 60

SORTS = {
    "popular": "in_stock DESC, reviews DESC",
    "price_asc": "in_stock DESC, price ASC",
    "price_desc": "in_stock DESC, price DESC",
    "rating": "in_stock DESC, rating DESC, reviews DESC",
    "discount": "in_stock DESC, discount_pct DESC",
}
_DIACRITICS = re.compile("[\u064B-\u065F\u0670\u0640]")


def normalize(text: str) -> str:
    t = _DIACRITICS.sub("", (text or "").lower().strip())
    for a in "أإآ":
        t = t.replace(a, "ا")
    return t.replace("ى", "ي").replace("ة", "ه")


def ensure_schema(c: sqlite3.Connection) -> None:
    """Older databases get the `is_dup` column (0 = real product, 1 = test duplicate) automatically."""
    cols = {r[1] for r in c.execute("PRAGMA table_info(products)")}
    if cols and "is_dup" not in cols:
        c.execute("ALTER TABLE products ADD COLUMN is_dup INTEGER DEFAULT 0")
        c.commit()


def connect(path: str | None = None) -> sqlite3.Connection:
    c = sqlite3.connect(path or DB_PATH)
    c.row_factory = sqlite3.Row
    ensure_schema(c)
    return c


def image_url(raw, base: str):
    if not raw:
        return None
    return raw if raw.startswith("http") else f"{base}/images/{raw}"


def to_json(r: sqlite3.Row, base: str) -> dict:
    return {
        "id": r["id"], "categoryId": r["category"], "subId": r["sub"],
        "nameEn": r["name_en"], "nameAr": r["name_ar"], "price": r["price"],
        "oldPrice": r["old_price"] if r["old_price"] and r["old_price"] > r["price"] else None,
        "unitEn": r["unit"], "rating": r["rating"], "reviews": r["reviews"],
        "inStock": bool(r["in_stock"]), "imageUrl": image_url(r["image_url"], base),
    }


def counts(c: sqlite3.Connection) -> dict:
    out = {r["category"]: r["n"] for r in c.execute("SELECT category, COUNT(*) n FROM products GROUP BY category")}
    for r in c.execute("SELECT category, sub, COUNT(*) n FROM products GROUP BY category, sub"):
        out[f"{r['category']}/{r['sub']}"] = r["n"]
    out["all"] = sum(v for k, v in out.items() if "/" not in k)
    out["deals"] = c.execute("SELECT COUNT(*) FROM products WHERE old_price > price").fetchone()[0]
    return out


def by_ids(c, ids: str, base: str) -> dict:
    wanted = [i for i in ids.split(",") if i][:200]
    rows = c.execute(f"SELECT * FROM products WHERE id IN ({','.join('?' * len(wanted))})", wanted).fetchall() if wanted else []
    return {"items": [to_json(r, base) for r in rows], "page": 1, "pageSize": len(rows), "total": len(rows), "totalPages": 1}


def query_products(c, base, category=None, sub=None, q=None, featured=None, sort="popular", offers=0,
                   min_price=None, max_price=None, min_rating=0.0, page=1, page_size=24, real_only=0) -> dict:
    page, page_size = max(1, page), max(1, min(page_size, MAX_PAGE_SIZE))
    where, args = [], []
    if category:
        where.append("category = ?"); args.append(category)
    if sub:
        where.append("sub = ?"); args.append(sub)
    if q:
        for tok in normalize(q).split():
            where.append("search_text LIKE ?"); args.append(f"%{tok}%")
    if featured == "deals":
        where.append("old_price > price AND in_stock = 1")
    elif featured == "recommended":
        where.append("in_stock = 1")
    if featured or real_only:  # curated lists and home rows never show test duplicates
        where.append("is_dup = 0")
    if offers:
        where.append("old_price > price")
    if min_rating:
        where.append("rating >= ?"); args.append(min_rating)
    scope = " AND ".join(where) or "1=1"

    price_where, price_args = [], []
    if min_price is not None:
        price_where.append("price >= ?"); price_args.append(min_price)
    if max_price is not None:
        price_where.append("price <= ?"); price_args.append(max_price)
    full = " AND ".join([scope] + price_where)

    bounds = c.execute(f"SELECT MIN(price), MAX(price) FROM products WHERE {scope}", args).fetchone()
    total = c.execute(f"SELECT COUNT(*) FROM products WHERE {full}", args + price_args).fetchone()[0]

    if featured == "recommended" and sort == "popular":
        order = "(rating * (1 + reviews / 500.0)) DESC"
    elif featured == "deals" and sort == "popular":
        order = "discount_pct DESC"
    else:
        order = SORTS.get(sort, SORTS["popular"])
    rows = c.execute(
        f"SELECT * FROM products WHERE {full} ORDER BY is_dup ASC, {order}, id LIMIT ? OFFSET ?",  # real products always first
        args + price_args + [page_size, (page - 1) * page_size],
    ).fetchall()
    return {
        "items": [to_json(r, base) for r in rows], "page": page, "pageSize": page_size, "total": total,
        "totalPages": max(1, -(-total // page_size)), "minPrice": bounds[0], "maxPrice": bounds[1],
    }
