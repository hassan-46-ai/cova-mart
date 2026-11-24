"""TEST ONLY: fills the catalogue with look-alike products so you can test paging with a big list.

    python pad_test_products.py --count 1000      # adds 1000 duplicates of your real products
    python pad_test_products.py --remove          # deletes all test duplicates (do this when real data is ready)

Each duplicate copies a real product (same photo, category, sub-category) with a slightly changed name
(Pepsi -> Ppsi) and a slightly different price. They are flagged is_dup = 1, and the API always lists the REAL products
first in every category / search / filter, and never puts duplicates in Home rows or Recommended / Hot deals.
Safe to run again: it removes the old duplicates first. Works on server/cova.db (or COVA_DB).
"""
import argparse

import common

VOWELS = set("aeiouAEIOUاوي")


def mutate(text: str, variant: int) -> str:
    """Pepsi -> Ppsi (variant 0: drop the first inner vowel) / Pespi (variant 1: swap two inner letters)."""
    words = text.split(" ")
    idx = [i for i, w in enumerate(words) if len(w) >= 4 and w.isalpha()] or [i for i, w in enumerate(words) if len(w) >= 3] or [0]
    i = idx[0] if variant == 0 else idx[-1]
    w = words[i]
    if variant == 0:
        for j in range(1, len(w) - 1):
            if w[j] in VOWELS:
                w = w[:j] + w[j + 1:]
                break
        else:
            w = w[:1] + w[2:]
    else:
        j = max(1, len(w) // 2 - 1)
        if j + 1 < len(w):
            w = w[:j] + w[j + 1] + w[j] + w[j + 2:]
    words[i] = w
    out = " ".join(words)
    return out if out != text else (text[:-1] or text)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--count", type=int, default=1000)
    ap.add_argument("--remove", action="store_true", help="only delete the test duplicates")
    args = ap.parse_args()

    c = common.connect()
    c.execute("DELETE FROM products WHERE is_dup = 1")
    if args.remove:
        c.commit()
        print("Test duplicates removed.")
        return
    real = [dict(r) for r in c.execute("SELECT * FROM products WHERE is_dup = 0 ORDER BY id")]
    if not real:
        raise SystemExit("No real products in the database.")
    cols = [k for k in real[0].keys()]
    for k in range(args.count):
        src = real[k % len(real)]
        round_no = k // len(real)                      # 0 for the first pass over the real products, 1 for the second...
        row = dict(src)
        row["id"] = f"{src['id']}-d{round_no + 1}"
        row["name_en"] = mutate(src["name_en"], round_no % 2) + (f" {round_no + 1}" if round_no >= 2 else "")
        row["name_ar"] = mutate(src["name_ar"], round_no % 2) if src["name_ar"] else src["name_ar"]
        factor = 0.9 + ((k * 37) % 23) / 100           # 0.90 .. 1.12
        row["price"] = max(1.0, round(src["price"] * factor * 2) / 2)
        if src["old_price"] and src["old_price"] > src["price"]:
            row["old_price"] = round(row["price"] * src["old_price"] / src["price"] * 2) / 2
        row["reviews"] = max(1, (src["reviews"] or 1) // 3)
        row["barcode"] = ""
        row["is_dup"] = 1
        if "search_text" in row:
            row["search_text"] = common.normalize(f"{row['name_en']} {row['name_ar']} {row.get('brand') or ''}")
        c.execute(f"INSERT INTO products ({','.join(cols)}) VALUES ({','.join('?' * len(cols))})", [row[x] for x in cols])
    c.commit()
    n = c.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    print(f"{len(real)} real + {args.count} test duplicates = {n} products.")
    ex = c.execute("SELECT name_en FROM products WHERE is_dup = 1 LIMIT 5").fetchall()
    print("examples:", [r[0] for r in ex])


if __name__ == "__main__":
    main()
