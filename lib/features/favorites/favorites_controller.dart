import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../core/providers/app_providers.dart';
import '../../data/models/product.dart';
import '../../data/services/local_store.dart';
import '../auth/auth_controller.dart';

/// Liked products, stored with their details so the list opens instantly (no server call).
class FavoritesController extends Notifier<Map<String, Product>> {
  late String _key;

  @override
  Map<String, Product> build() {
    _key = StoreKeys.favorites(ref.watch(userIdProvider));
    final raw = ref.read(localStoreProvider).readJson(_key);
    final out = <String, Product>{};
    if (raw is List) {
      for (final e in raw) {
        if (e is! Map) continue; // older versions stored only ids
        try {
          final p = Product.fromJson(Map<String, dynamic>.from(e));
          out[p.id] = p;
        } catch (_) {}
      }
    }
    return out;
  }

  void toggle(Product product) {
    final next = {...state};
    if (next.remove(product.id) == null) next[product.id] = product;
    state = next;
    ref.read(localStoreProvider).writeJson(_key, [for (final p in next.values) p.toJson()]);
  }
}

final favoritesProvider = NotifierProvider<FavoritesController, Map<String, Product>>(FavoritesController.new);

final isFavoriteProvider = Provider.family<bool, String>(
  (ref, id) => ref.watch(favoritesProvider.select((s) => s.containsKey(id))),
);
