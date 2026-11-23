# Cova Mart – Egyptian product image importer update

This patch updates the Talabat public-page image importer for the 400 product records in the current Cova Mart catalogue. It does not replace `assets/data/catalog.json` or remove existing product images.

## Install
Copy `tools/import_talabat_mart_images.py` from this ZIP into the matching `tools` folder in your Cova Mart project, replacing the old script. Keep your existing catalogue and assets.

## Install dependencies (PowerShell, from project root)
```powershell
py -m pip install --upgrade playwright pillow
py -m playwright install chromium
```

## Test first (10 catalogue identities)
```powershell
py tools/import_talabat_mart_images.py --limit 10 --headful
```

## Run for the full catalogue
```powershell
py tools/import_talabat_mart_images.py --headful
```

## Review
Check `tools/talabat_mart_image_report.csv` before publishing. The importer:
- only reads public product cards rendered in the visible browser;
- requires a strong product-name match;
- skips ambiguous pack-size matches rather than putting the wrong size image on a product;
- rejects non-image responses, tiny images, and unsuitable aspect ratios;
- does not overwrite existing product image files;
- leaves unmatched products unchanged.

The default store URL is the public Talabat Mart Masaken El Rehab page. Results are store/location-specific and cannot guarantee every Egyptian product or all Egypt-wide catalogue coverage. If the site blocks access or requires an unavailable selection, stop; do not bypass it. Confirm you have permission to reuse downloaded images in your app.
