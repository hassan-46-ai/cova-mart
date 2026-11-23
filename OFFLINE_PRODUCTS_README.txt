COVA MART - OFFLINE PRODUCT CATALOGUE

This update bundles the 531 barcode-named product photos into assets/products/ and
changes ProductImage to load assets locally. Product photos will not require a server
or internet once the local catalogue has been generated.

ONE-TIME PRODUCT IDENTIFICATION (internet required only during this step)
1. Open a terminal in the Cova Mart project root.
2. Run: python tools/import_local_products.py --limit 10
   This tests the first 10 barcode lookups and saves a resumable cache.
3. If the test works, run: python tools/import_local_products.py
   It processes all barcode photos. Open Food Facts currently rate-limits product
   reads to 15 requests/minute, so the full import may take around 35-40 minutes.
   The cache is saved after every lookup. If interrupted, run the same command again.
4. Run: flutter pub get
5. Run: flutter run

OFFLINE RUNTIME
After the import and Flutter build, product names, catalogue JSON, and product photos
are bundled into the app. No product API/server or internet is needed to browse them.

IMPORTANT DATA NOTES
- Only barcodes found by Open Food Facts with a product name are added. The final
  catalogue may contain fewer than 531 products if some barcodes are not in its data.
- Open Food Facts does not provide reliable Egyptian retail prices. Imported products
  deliberately have price 0 EGP rather than invented prices. Set actual prices before
  using checkout or accepting orders.
- Some products may not have Arabic names in the source; those use the available name.
- Review Open Food Facts ODbL data terms and attribution/share-alike requirements before
  distributing the resulting catalogue.
