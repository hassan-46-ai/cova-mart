#!/usr/bin/env python3
"""Turns product photos into clean PACKSHOTS: background removed, product centred, same size, WebP with transparency.

    pip install "rembg[cpu]" pillow          (first run downloads a ~170 MB AI model once; after that it works offline)

    python3 tools/make_packshots.py photos/                      # photos named by barcode/SKU: 6223000123456.jpg
    python3 tools/make_packshots.py photos/ --update-csv products_off.csv --preview
    python3 tools/make_packshots.py server/images/ --force       # also cleans photos downloaded from Open Food Facts

Result: server/images/<name>.webp  (800x800, transparent, ~30 KB each) and, with --update-csv, the `image` column
of your products CSV is pointed to them. The app shows them on a clean tile, like Talabat / Spinneys do.

WHERE THE PHOTOS COME FROM (this tool cannot invent photos):
  1. SUPPLIERS / BRANDS (best): packshot folders (white or transparent background, 1000+ px) that distributors give
     retailers who stock their products. Ask your sales rep or the brand's trade / marketing contact.
     GS1 Egypt (the barcode registry) may also offer product data + images to retailers - ask them.
  2. YOUR OWN PHOTOS (shelf is right there): phone on a stand, product on a white sheet, daylight or two lamps,
     straight-on, the whole pack visible, filled frame. Name each file with the barcode (a barcode-scanner app
     helps). 10-15 seconds per product, then this script does the rest.
  3. Open Food Facts photos are only 400 px and user-shot: this tool can cut the background, but it cannot add
     resolution. Use them as a stop-gap and replace the top sellers.
Don't copy photos from other shops' websites (they and the brands own them).

Files that are too small (< 600 px) are still processed but listed in packshot_report.csv as LOW-RES.
"""
import argparse
import csv
import sys
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}


def trim_and_center(cut: Image.Image, size: int = 800, pad: float = 0.07):
    """Crop to the product (alpha > 16), scale it to fit with `pad` margin, centre on a transparent square."""
    alpha = cut.getchannel("A").point(lambda a: 255 if a > 16 else 0)
    box = alpha.getbbox()
    if not box:
        return None
    cut = cut.crop(box)
    inner = size * (1 - 2 * pad)
    scale = min(inner / cut.width, inner / cut.height)
    new = cut.resize((max(1, round(cut.width * scale)), max(1, round(cut.height * scale))), Image.LANCZOS)
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    canvas.paste(new, ((size - new.width) // 2, (size - new.height) // 2), new)
    return canvas


def make_preview(files, out_dir, path):
    tiles = [Image.open(out_dir / f"{f.stem}.webp").convert("RGBA").resize((200, 200)) for f in files[:60]
             if (out_dir / f"{f.stem}.webp").exists()]
    if not tiles:
        return
    cols = 10
    rows = -(-len(tiles) // cols)
    sheet = Image.new("RGB", (cols * 210, rows * 210), (240, 242, 244))
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % cols) * 210 + 5, (i // cols) * 210 + 5), t)
    sheet.save(path, quality=88)
    print("Preview:", path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input", help="folder with photos (file name = barcode / SKU)")
    ap.add_argument("--out", default=str(ROOT / "server" / "images"))
    ap.add_argument("--size", type=int, default=800)
    ap.add_argument("--model", default="isnet-general-use", help="rembg model (u2net, isnet-general-use, birefnet-general...)")
    ap.add_argument("--force", action="store_true", help="redo files that already have a .webp")
    ap.add_argument("--update-csv", help="products CSV whose `image` column should point to the new .webp files")
    ap.add_argument("--preview", action="store_true", help="write packshot_preview.jpg to check results quickly")
    args = ap.parse_args()

    src, out = Path(args.input), Path(args.out)
    files = sorted(f for f in src.iterdir() if f.suffix.lower() in EXTS)
    if not files:
        sys.exit(f"No photos found in {src}")
    out.mkdir(parents=True, exist_ok=True)

    try:
        from rembg import new_session, remove
    except ImportError:
        sys.exit('Install the background remover first:  pip install "rembg[cpu]" pillow')
    session = new_session(args.model)

    report, done = [], 0
    for i, f in enumerate(files, 1):
        target = out / f"{f.stem}.webp"
        if target.exists() and not args.force:
            continue
        try:
            img = ImageOps.exif_transpose(Image.open(f)).convert("RGB")
            low = min(img.size) < 600
            img.thumbnail((2000, 2000))  # phone photos are huge; this keeps it fast
            cut = remove(img, session=session)
            result = trim_and_center(cut, args.size)
            if result is None:
                report.append([f.name, "FAILED", "nothing detected"])
                continue
            result.save(target, "WEBP", quality=88, method=6)
            done += 1
            if low:
                report.append([f.name, "LOW-RES", f"{min(img.size)} px - will look soft"])
            print(f"[{i}/{len(files)}] {f.name} -> {target.name}")
        except Exception as e:  # one bad file must not stop the batch
            report.append([f.name, "FAILED", str(e)])
            print(f"[{i}/{len(files)}] {f.name} FAILED: {e}")

    if args.update_csv:
        p = Path(args.update_csv)
        with open(p, encoding="utf-8-sig", newline="") as fh:
            reader = csv.DictReader(fh)
            cols, rows = reader.fieldnames, list(reader)
        n = 0
        for r in rows:
            for key in (r.get("barcode"), r.get("sku")):
                if key and (out / f"{key}.webp").exists():
                    r["image"] = f"{key}.webp"
                    n += 1
                    break
        with open(p, "w", encoding="utf-8-sig", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=cols)
            w.writeheader()
            w.writerows(rows)
        print(f"{n} rows in {p} now use a packshot")

    if report:
        with open("packshot_report.csv", "w", encoding="utf-8", newline="") as fh:
            csv.writer(fh).writerows([["file", "status", "note"]] + report)
        print(f"{len(report)} files need attention -> packshot_report.csv")
    if args.preview:
        make_preview(files, out, "packshot_preview.jpg")
    print(f"Done: {done} packshots in {out}")


if __name__ == "__main__":
    main()
