import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'app.dart';
import 'core/config/app_config.dart';
import 'core/notifications/notification_service.dart';
import 'core/providers/app_providers.dart';
import 'data/models/catalog.dart';
import 'data/repositories/api_product_repository.dart';
import 'data/repositories/category_loader.dart';
import 'data/repositories/local_product_repository.dart';
import 'data/repositories/product_repository.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await SystemChrome.setPreferredOrientations([DeviceOrientation.portraitUp]);

  final prefs = await SharedPreferences.getInstance();
  final categories = await loadCategories();

  // Server mode: products are fetched page by page. No server configured: small bundled demo.
  final ProductRepository repository;
  if (AppConfig.apiBaseUrl.isEmpty) {
    repository = LocalProductRepository(await Catalog.load());
  } else {
    repository = ApiProductRepository(AppConfig.apiBaseUrl);
  }

  final notifications = NotificationService();
  await notifications.init();

  runApp(
    ProviderScope(
      overrides: [
        sharedPrefsProvider.overrideWithValue(prefs),
        categoriesProvider.overrideWithValue(categories),
        productRepositoryProvider.overrideWithValue(repository),
        notificationServiceProvider.overrideWithValue(notifications),
      ],
      child: const CovaApp(),
    ),
  );
}
