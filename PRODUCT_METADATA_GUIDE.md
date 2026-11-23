# Cova Mart product metadata (5,000 rows)

## What changed
- The original `assets/data/catalog.json` is unchanged: every product remains the same 11-field row and all 5,000 IDs are preserved.
- Added `assets/data/product_metadata.json`, a companion record for each product ID.
- Added `tools/product_metadata_template.csv`, with one row per product/pack size.
- `Product` now exposes optional `brand`, `barcode`, and `imageSearchTerms`. `Catalog.load()` reads the companion metadata file.
- Search includes the optional brand, barcode, and image aliases.

## Important accuracy rule
The original catalog is a generated generic catalog. It does not contain verified brands, GTIN/EAN/UPC barcodes, supplier references, or package photos. Therefore this update deliberately leaves brand and barcode blank instead of inventing them. Each metadata record is marked as needing verification.

A barcode belongs to a specific package size/variant. Do not copy one barcode across 250 g, 500 g, and 1 kg variants. For fresh loose produce, leave barcode blank unless the item really has a PLU/GTIN used by your store.

## Add real supplier data
1. Open `tools/product_metadata_template.csv` in Excel.
2. Fill `brand`, `barcode`, `image_url`, and `supplier_or_source` only from the actual package, supplier list, or authorized brand asset library.
3. Save as CSV (UTF-8).
4. Run:

```powershell
py tools/import_product_metadata.py tools/product_metadata_template.csv
```

The importer validates GTIN/EAN/UPC length and digits, preserves blank fields, and updates metadata only. It does not change product names, prices, categories, or the 11-field catalog rows.

## Image policy
- Packaged grocery/care/home products: use the exact brand and package variant where possible.
- Fresh produce: use a real photo of the actual fruit/vegetable/herb.
- Bakery: use a photo of the actual bakery item.
- Never mark an image verified until the product and package match.
- Keep source and licence/permission records for every downloaded image. Prefer supplier-provided product photography or photos you take yourself.

## Check the app
```powershell
flutter pub get
flutter run
```
