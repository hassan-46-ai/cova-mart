import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../core/providers/app_providers.dart';
import '../../data/models/cart.dart';
import '../../data/models/product.dart';
import '../../data/services/local_store.dart';
import '../auth/auth_controller.dart';

class CartItem {
  const CartItem(this.product, this.qty);

  final Product product;
  final int qty;
}

class CartState {
  const CartState({this.items = const {}, this.promo});

  /// product id -> product (as last seen) + quantity.
  final Map<String, CartItem> items;
  final String? promo;
}

class CartController extends Notifier<CartState> {
  late String _key;

  @override
  CartState build() {
    _key = StoreKeys.cart(ref.watch(userIdProvider));
    final raw = ref.read(localStoreProvider).readJson(_key);
    if (raw is! Map || raw['items'] is! List) return const CartState();
    final items = <String, CartItem>{};
    for (final e in raw['items'] as List) {
      if (e is! Map) continue;
      try {
        final p = Product.fromJson(Map<String, dynamic>.from(e['p'] as Map));
        items[p.id] = CartItem(p, (e['q'] as num).toInt());
      } catch (_) {
        // ignore entries saved by an older version
      }
    }
    return CartState(items: items, promo: raw['promo'] as String?);
  }

  int qtyOf(String id) => state.items[id]?.qty ?? 0;

  void add(Product product, {int qty = 1}) =>
      _set({...state.items, product.id: CartItem(product, qtyOf(product.id) + qty)});

  void decrement(String id) {
    final item = state.items[id];
    if (item == null) return;
    if (item.qty <= 1) {
      remove(id);
    } else {
      _set({...state.items, id: CartItem(item.product, item.qty - 1)});
    }
  }

  void remove(String id) => _set({...state.items}..remove(id));

  void clear() {
    state = const CartState();
    _persist();
  }

  /// Returns false when the code is unknown.
  bool applyPromo(String code) {
    if (Promos.find(code) == null) return false;
    state = CartState(items: state.items, promo: code.trim().toUpperCase());
    _persist();
    return true;
  }

  void removePromo() {
    state = CartState(items: state.items);
    _persist();
  }

  /// Re-reads prices / stock of everything in the cart from the server (one request).
  /// Offline? The cart keeps working with the last known data.
  Future<void> refreshPrices() async {
    if (state.items.isEmpty) return;
    try {
      final fresh = await ref.read(productRepositoryProvider).byIds(state.items.keys.toList());
      final next = {...state.items};
      for (final p in fresh) {
        final old = next[p.id];
        if (old != null) next[p.id] = CartItem(p, old.qty);
      }
      _set(next);
    } catch (_) {}
  }

  void _set(Map<String, CartItem> items) {
    state = CartState(items: items, promo: state.promo);
    _persist();
  }

  void _persist() {
    ref.read(localStoreProvider).writeJson(_key, {
      'items': [
        for (final i in state.items.values) {'p': i.product.toJson(), 'q': i.qty},
      ],
      'promo': state.promo,
    });
  }
}

final cartProvider = NotifierProvider<CartController, CartState>(CartController.new);

/// Quantity of one product in the cart (rebuilds only that product's widgets).
final cartQtyProvider = Provider.family<int, String>(
  (ref, id) => ref.watch(cartProvider.select((s) => s.items[id]?.qty ?? 0)),
);

final cartSummaryProvider = Provider<CartSummary>((ref) {
  final cart = ref.watch(cartProvider);
  return CartSummary.compute([for (final i in cart.items.values) CartLine(i.product, i.qty)], cart.promo);
});
