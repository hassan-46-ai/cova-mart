# Cova Mart: Flutter app

A neighbourhood-mart delivery app. Arabic + English (RTL), light + dark, OpenStreetMap delivery location.
Brand: `#38FFF8` cyan on `#000000` black, taken from the Cova Mart logo.

## Run it

```bash
# 1. Generate the android/ios folders once (in a temp folder, then copy them in)
flutter create --org com.cova --project-name cova_mart --platforms=android,ios ../cova_platform
cp -r ../cova_platform/android ../cova_platform/ios .

# 2. Add the permissions below, then:
flutter pub get
dart run flutter_launcher_icons      # app icon from assets/images/app_icon.png
flutter run
```

**Android** (`android/app/src/main/AndroidManifest.xml`, inside `<manifest>`):
```xml
<uses-permission android:name="android.permission.INTERNET"/>
<uses-permission android:name="android.permission.ACCESS_FINE_LOCATION"/>
<uses-permission android:name="android.permission.ACCESS_COARSE_LOCATION"/>
```
**iOS** (`ios/Runner/Info.plist`):
```xml
<key>NSLocationWhenInUseUsageDescription</key>
<string>Cova Mart uses your location to set the delivery address.</string>
```

## Products: fetched page by page from a server
The app **never loads the whole catalogue**. Lists (category, search, deals, "all products") show **24 products per page**
with a page bar (‹ 1 … 4 5 6 … 25 ›); opening another page fetches it and **drops the previous one** (nothing piles up in
memory). The home screen loads each row (recommended, deals, coffee, produce) by itself with a small request, the
product page loads by id when needed, and the cart / favourites keep their own copy of the products so they open
instantly and work offline (prices are refreshed from the server when you open the cart and before placing an order).

* **No server configured** → the app runs on a small bundled demo (400 products) so you can try it right away.
* **Server configured** (`--dart-define=API_BASE_URL=https://api.yourdomain.com`) → everything comes from your server.

### The server (`server/`)
FastAPI + SQLite, one small file each: `app.py` (API), `common.py` (queries), `load_data.py` (CSV -> database).
```bash
cd server
pip install -r requirements.txt
python load_data.py --demo 5000        # generic demo data, to test paging with 5000 products
# or with YOUR data:  python load_data.py my_products.csv
uvicorn app:app --host 0.0.0.0 --port 8000      # http://localhost:8000/docs shows the API
```
Run the app against it: `flutter run --dart-define=API_BASE_URL=http://10.0.2.2:8000` (Android emulator),
`http://localhost:8000` (Chrome), or `http://<your-PC-ip>:8000` (real phone, same Wi-Fi).
Plain `http` is blocked on Android by default: for development add `android:usesCleartextTraffic="true"` to the
`<application>` tag in AndroidManifest.xml; in production use `https`.
Deploy anywhere that runs Python or Docker (Render, Railway, Fly.io, a VPS): upload `app.py`, `common.py`,
`cova.db`, `images/` (a `Dockerfile` is included).

### Where the real products and photos come from
Talabat / Spinneys / other shops' catalogues and photos belong to them and to the brands: don't scrape or copy them.
Legitimate sources that give you **products and photos together**:
1. **Your suppliers / distributors**: they give retailers a price list with barcodes + a packshot library. Best option.
2. **Open Food Facts + Open Beauty Facts** (open databases with real front-of-pack photos, free with credit; the credit is
   already in the app's About dialog). Run on your PC (needs internet; takes a while because they allow ~10 requests/minute):
   ```bash
   pip install requests
   python tools/off_to_csv.py --country egypt,saudi-arabia,united-arab-emirates,jordan,lebanon,kuwait --limit 4000 --download --estimate-prices --out products_off.csv
   python tools/off_to_csv.py --source beauty --country egypt,saudi-arabia,united-arab-emirates --download --estimate-prices --out products_off.csv
   python server/load_data.py products_off.csv
   ```
   * **Resumable**: progress is saved after every page. If the internet drops, run the SAME command again and it continues
     (it waits and retries by itself first). `--fresh` starts over (photos already downloaded are reused).
   * The second command adds **Personal Care** (shampoo, soap, toothpaste...) into the same CSV. Nothing open exists for
     cleaning products: categories with no products are hidden in the app automatically (and empty sub-categories too).
   * Egypt alone has only about 1,000 products in Open Food Facts, and not all have a photo; neighbouring countries add the
     same regional brands. `--cap 400` limits products per category.
   * Categories come from the database tags, then from words in the product name. Skim the CSV and delete wrong rows.
   * `--download` saves photos to `server/images/<barcode>.jpg`; if a photo download keeps failing the row keeps OFF's photo
     URL instead (the app shows both).
   * **Prices are not in these databases.** `--estimate-prices` fills made-up placeholders to test; before launch put your
     real prices in the `price` column (match on `barcode`). Rows without a price are skipped by the loader.
   * Arabic names are rarely available: `name_ar` copies the English name when missing: translate that column.
   * It prints the categories it could not map; add them to `RULES` / `NAME_RULES` in the script to get more products.
   * `tools/sample_off_products.csv` is one real record in the exact format.
3. **Your own photos** (phone + white sheet) in `server/images/`, file name in the CSV `image` column.

CSV format: `tools/products_template.csv` (`image` = https URL or a file name inside `server/images/`).

## Packshots: good, background-free product photos
The app shows each product whole, centred on a clean light tile, so **transparent packshots** look best.
`tools/make_packshots.py` turns any photo into one (background removed, centred, 800 px WebP, ~30 KB):
```bash
pip install "rembg[cpu]" pillow
python tools/make_packshots.py photos/ --update-csv products_off.csv --preview
```
Photos must be named by barcode/SKU (`6223000123456.jpg`). Photos come from (1) your **suppliers/brands** (they give
retailers packshot folders: best quality), (2) your **own photos** (phone on a stand, product on a white sheet, daylight,
straight-on, ~15 s per product), (3) Open Food Facts as a stop-gap (only 400 px, so cut-outs stay soft).
`--update-csv` points the CSV's `image` column at the new files; copy nothing else: the server already serves
`server/images/`. See the header of the script for the shooting tips.

## Run the app with photos (check this first if photos do not show)
1. Start the server: `cd server`, `uvicorn app:app --host 0.0.0.0 --port 8000`. Open **http://localhost:8000/health** in a
   browser: it must show your product count and `image_file_on_disk`; open the `sample_image` link, you must see a photo.
2. Run the app. In a **debug run** (green Run button in Android Studio) the app finds the server by itself
   (`localhost:8000`, or `10.0.2.2:8000` on the Android emulator). If it cannot, a red **DEMO · NO SERVER** corner banner
   appears: that is the bundled demo, which has **no photos**. On a real phone use
   `--dart-define=API_BASE_URL=http://<your-PC-ip>:8000` (Android Studio: Run > Edit Configurations > Additional run args).
3. A photo that fails to load is logged in the console as `Cova: photo failed to load: <url> -> <error>`.

## Testing with a big catalogue (test duplicates)
```bash
cd server
python pad_test_products.py --count 1000      # +1000 look-alike products (name slightly changed, same photo)
python pad_test_products.py --remove          # delete them when real data is ready
```
The server always lists **real products first** in every category, search and filter, and never shows duplicates in Home
rows or Recommended / Hot deals. Safe to run again.

## Order notifications (setup required once)
The app schedules "preparing", "on the way" and "delivered" notifications when an order is placed (they also
arrive when the app is closed). Tapping one opens that order. A switch in **More → Order notifications** turns them off.
After `flutter pub get`, add the following, then **stop the app and run it again** (not hot reload).

**1. `android/app/src/main/AndroidManifest.xml`**: next to the other `<uses-permission>` lines:
```xml
<uses-permission android:name="android.permission.POST_NOTIFICATIONS"/>
<uses-permission android:name="android.permission.SCHEDULE_EXACT_ALARM"/>
<uses-permission android:name="android.permission.RECEIVE_BOOT_COMPLETED"/>
<uses-permission android:name="android.permission.VIBRATE"/>
```
and inside `<application>` (after the `<activity>` block):
```xml
<receiver android:exported="false" android:name="com.dexterous.flutterlocalnotifications.ScheduledNotificationReceiver"/>
<receiver android:exported="false" android:name="com.dexterous.flutterlocalnotifications.ScheduledNotificationBootReceiver">
  <intent-filter>
    <action android:name="android.intent.action.BOOT_COMPLETED"/>
    <action android:name="android.intent.action.MY_PACKAGE_REPLACED"/>
    <action android:name="android.intent.action.QUICKBOOT_POWERON"/>
    <action android:name="com.htc.intent.action.QUICKBOOT_POWERON"/>
  </intent-filter>
</receiver>
```

**2. `android/app/build.gradle.kts`** (the plugin needs Java 8+ desugaring):
```kotlin
android {
    compileOptions {
        isCoreLibraryDesugaringEnabled = true
        sourceCompatibility = JavaVersion.VERSION_11
        targetCompatibility = JavaVersion.VERSION_11
    }
}
dependencies {
    coreLibraryDesugaring("com.android.tools:desugar_jdk_libs:2.1.4")
}
```
(If your file is `build.gradle` / Groovy: `coreLibraryDesugaringEnabled true` and `coreLibraryDesugaring 'com.android.tools:desugar_jdk_libs:2.1.4'`.)

**3. iOS** `ios/Runner/AppDelegate.swift`, inside `didFinishLaunchingWithOptions` before `return`:
```swift
if #available(iOS 10.0, *) {
  UNUserNotificationCenter.current().delegate = self as? UNUserNotificationCenterDelegate
}
```

**Test it:** place an order, then go to the home screen or close the app. Notifications arrive after about
40 seconds, 2 minutes and 5 minutes (the demo timeline in `Order.stageSeconds`).
* Android 13+ asks for permission the first time you place an order.
* "Force stop" in Android settings cancels scheduled alerts. Swiping the app away is fine.
* Some phone brands (Xiaomi, Huawei, Oppo…) kill background alarms: allow "Autostart"/unrestricted battery for the app.

**Real push (Firebase) later:** these are local notifications because the app has no server yet. With a backend,
switch to Firebase Cloud Messaging: the server sends a push when the real order status changes. Only
`lib/core/notifications/notification_service.dart` needs to change.

## Location not working?
The picker now tells you the exact reason. The usual fixes:
1. **"permission is missing from the app configuration"** → add the permissions listed above to
   `AndroidManifest.xml` / `Info.plist`, then stop the app and run it again (not hot reload).
2. **GPS is turned off** → turn on Location; the message has a Settings button.
3. **Blocked / denied** → app settings → Permissions → Location → allow. (Use the Settings button.)
4. **Android emulator** → the emulator has no GPS by default: `⋮` (Extended controls) → Location → set a point → Send.
   On a real phone, test outdoors or near a window the first time.
You can always search an address in the box on the map instead of using GPS.

## Category pictures
`assets/categories/*.png` are drawn by `tools/make_category_art.py` (Cova cyan circle + flat objects).
Edit a `draw` function and run `python3 tools/make_category_art.py` to change one. Replace any PNG with your own artwork of the same name.

## Structure
```
lib/
  core/        config, theme (colours, fonts), router, l10n, shared widgets, utils
  data/        models, services (OSM geocoding, GPS, storage), repositories
  features/    splash, onboarding, auth, home, categories (+filters), product, search,
               favorites, cart, checkout, orders (+tracking), map (picker + addresses), profile, shell
server/        product API (FastAPI + SQLite) + data loader
tools/         demo catalogue, Open Food Facts -> CSV, category art, localisation generator
```
State: Riverpod · Navigation: go_router · Storage: shared_preferences.

## Behaviour notes
* Closing and reopening the app returns you to the screen you were on (tabs, product, cart, checkout, orders…).
  Login, onboarding, the map picker and the success page are never restored. Remove the `router.routerDelegate.addListener(remember)`
  block in `core/router/app_router.dart` to always start at Home instead.

## Languages
All text lives in `tools/gen_l10n.py` (English + Arabic side by side).
Edit it, then `python3 tools/gen_l10n.py` regenerates `lib/core/l10n/*` and fails if any used key is missing.

## What is demo / needs a backend before launch
* **Auth** is local to the device (`AuthRepository`). Swap for Firebase/your API.
* **Orders / status** are stored locally; the tracking status is simulated by time (`Order.statusAt`).
* **Card payment** is a demo form: nothing is stored or charged. Integrate a gateway (Paymob, Fawry, Stripe…).
* **Promo codes** `COVA25` (25% up to 100 EGP) and `COVA10`: validated locally in `data/models/cart.dart`.
* **OSM**: public tile/Nominatim servers have usage limits. Fine for development; use a hosted provider for production.
* **Fonts** (Manrope/Cairo) download at runtime via `google_fonts`; bundle them in `assets/` for offline first launch.
* Delivery rules (fee 15, free over 300, minimum 50, 30 min) are in `core/config/app_config.dart`.

> This code was written without a Flutter SDK available, so it has not been compiled. Run `flutter analyze`
> first: if it reports anything, send me the output and I'll fix it.
