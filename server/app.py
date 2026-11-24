"""Cova Mart product API (FastAPI + SQLite). The app asks for ONE page at a time.

    pip install -r requirements.txt
    python load_data.py --demo 5000          # or: python load_data.py your_products.csv
    uvicorn app:app --host 0.0.0.0 --port 8000

Endpoints
  GET /products?category=&sub=&q=&featured=recommended|deals&sort=popular|price_asc|price_desc|rating|discount
               &offers=1&min_price=&max_price=&min_rating=&page=1&page_size=24   -> one page + totals
  GET /products?ids=a,b,c        -> those products (cart refresh, reorder)
  GET /products/{id}
  GET /counts                    -> items per category (+ "all", "deals")
  GET /health
Images: put files in server/images/ and set the CSV `image` column to the file name (or use full https URLs).
"""
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

import common

IMAGES = Path(__file__).with_name("images")
IMAGES.mkdir(exist_ok=True)

app = FastAPI(title="Cova Mart API", version="1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["GET"], allow_headers=["*"])
app.mount("/images", StaticFiles(directory=IMAGES), name="images")


def _base(request: Request) -> str:
    return str(request.base_url).rstrip("/")


@app.get("/health")
def health(request: Request):
    """Open http://<server>:8000/health in a browser to check the server, the database and the photos."""
    with common.connect() as c:
        total = c.execute("SELECT COUNT(*) FROM products").fetchone()[0]
        dups = c.execute("SELECT COUNT(*) FROM products WHERE is_dup = 1").fetchone()[0]
        sample = c.execute("SELECT image_url FROM products WHERE image_url IS NOT NULL AND is_dup = 0 LIMIT 1").fetchone()
    files = len([f for f in IMAGES.iterdir() if f.is_file() and f.name != ".gitkeep"])
    return {
        "ok": True, "products": total, "test_duplicates": dups, "image_files_on_disk": files,
        "sample_image": common.image_url(sample[0], _base(request)) if sample else None,
    }


@app.get("/counts")
def counts():
    with common.connect() as c:
        return common.counts(c)


@app.get("/products/{product_id}")
def one(product_id: str, request: Request):
    with common.connect() as c:
        r = c.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
    if not r:
        raise HTTPException(404, "Product not found")
    return common.to_json(r, _base(request))


@app.get("/products")
def products(
    request: Request,
    category: str | None = None, sub: str | None = None, q: str | None = None,
    featured: str | None = None, sort: str = "popular", offers: int = 0,
    min_price: float | None = None, max_price: float | None = None, min_rating: float = 0,
    page: int = Query(1, ge=1), page_size: int = Query(24, ge=1, le=common.MAX_PAGE_SIZE),
    ids: str | None = None, real_only: int = 0,
):
    with common.connect() as c:
        if ids:
            return common.by_ids(c, ids, _base(request))
        return common.query_products(
            c, _base(request), category=category, sub=sub, q=q, featured=featured, sort=sort, offers=offers,
            min_price=min_price, max_price=max_price, min_rating=min_rating, page=page, page_size=page_size,
            real_only=real_only)
