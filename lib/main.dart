import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'app.dart';
import 'core/notifications/notification_service.dart';
import 'core/providers/app_providers.dart';
import 'data/models/catalog.dart';
import 'data/repositories/category_loader.dart';
import 'data/repositories/local_product_repository.dart';

/// This build uses the bundled catalogue and images only.
/// No localhost, API server, or network connection is needed for products.
Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await SystemChrome.setPreferredOrientations([DeviceOrientation.portraitUp]);

  final prefs = await SharedPreferences.getInstance();
  final categories = await loadCategories();
  final catalog = await Catalog.load();
  final repository = LocalProductRepository(catalog);

  final notifications = NotificationService();
  await notifications.init();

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
}
