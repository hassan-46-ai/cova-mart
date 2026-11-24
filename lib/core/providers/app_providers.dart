import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../../data/models/category.dart';
import '../../data/repositories/auth_repository.dart';
import '../../data/repositories/product_repository.dart';
import '../../data/services/local_store.dart';
import '../../data/services/location_service.dart';
import '../../data/services/nominatim_service.dart';
import '../notifications/notification_service.dart';

/// Overridden in `main()` with the real instances loaded before `runApp`.
final sharedPrefsProvider = Provider<SharedPreferences>(
  (ref) => throw UnimplementedError('sharedPrefsProvider must be overridden'),
);

final productRepositoryProvider = Provider<ProductRepository>(
  (ref) => throw UnimplementedError('productRepositoryProvider must be overridden'),
);

/// True when the app runs on the bundled demo (no product server found).
final demoModeProvider = Provider<bool>((ref) => false);

final categoriesProvider = Provider<List<Category>>(
  (ref) => throw UnimplementedError('categoriesProvider must be overridden'),
);

/// One category by id (null for the special ids deals / all / recommended).
final categoryProvider = Provider.family<Category?, String>((ref, id) {
  for (final c in ref.watch(categoriesProvider)) {
    if (c.id == id) return c;
  }
  return null;
});

final notificationServiceProvider = Provider<NotificationService>(
  (ref) => throw UnimplementedError('notificationServiceProvider must be overridden'),
);

final localStoreProvider = Provider<LocalStore>((ref) => LocalStore(ref.watch(sharedPrefsProvider)));

final authRepositoryProvider = Provider<AuthRepository>((ref) => AuthRepository(ref.watch(localStoreProvider)));

final nominatimProvider = Provider<NominatimService>((ref) => NominatimService());

final locationServiceProvider = Provider<LocationService>((ref) => LocationService());
