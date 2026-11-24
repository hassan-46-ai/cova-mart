# Cova Mart — offline product catalogue

This project build does not start, discover, or call `localhost:8000` for products.

## Product data and images
- Product records are bundled in `assets/data/catalog.json`.
- Product photos are bundled in `assets/products/`.
- The catalogue contains 1,531 products, with image paths mapped to local assets.
- The app loads products through `LocalProductRepository` and displays local photos with `Image.asset`.
- Product browsing and photos work without a backend or internet connection.

## Run on Android
1. Extract the project.
2. Open the project folder in Android Studio or VS Code.
3. Run `flutter pub get`.
4. Connect your Android phone with USB debugging enabled.
5. Run `flutter run`.

No `API_BASE_URL`, localhost address, Python server, or image server is required.

Note: map tiles and address search may still use OpenStreetMap internet services. Product catalogue and product images are local/offline.
