import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'app.dart';
import 'core/lifecycle/session_marker.dart';
import 'core/notifications/notification_service.dart';
import 'core/providers/app_providers.dart';
import 'data/models/catalog.dart';
import 'data/repositories/category_loader.dart';
import 'data/repositories/local_product_repository.dart';

/// This build uses the bundled catalogue and images only.
/// No localhost, API server, or network connection is needed for products.
Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();

  // Smaller decoded-image cache (default 100 MB / 1000 images): less memory
  // means Android is less likely to kill the app while it is in the background.
  final imageCache = PaintingBinding.instance.imageCache;
  imageCache.maximumSizeBytes = 64 << 20;
  imageCache.maximumSize = 400;

  // Cold start: these are independent, so run them at the same time instead of
  // one after another (startup now costs the slowest one, not the sum).
  final notifications = NotificationService();
  final (_, prefs, categories, catalog, _) = await (
    SystemChrome.setPreferredOrientations([DeviceOrientation.portraitUp]),
    SharedPreferences.getInstance(),
    loadCategories(),
    Catalog.load(),
    notifications.init(),
  ).wait;
  final repository = LocalProductRepository(catalog);

  runApp(
    ProviderScope(
      overrides: [
        sharedPrefsProvider.overrideWithValue(prefs),
        categoriesProvider.overrideWithValue(categories),
        productRepositoryProvider.overrideWithValue(repository),
        notificationServiceProvider.overrideWithValue(notifications),
        demoModeProvider.overrideWithValue(false),
      ],
      child: const CovaApp(),
    ),
  );

  // Not needed for the first frame.
  SessionMarker.init();
}
