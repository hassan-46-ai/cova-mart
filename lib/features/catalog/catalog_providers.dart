import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../core/providers/app_providers.dart';
import '../../data/models/category.dart';
import '../../data/models/product.dart';
import '../../data/models/product_query.dart';

/// Items per category (shown on the Categories screen). Loads in the background.
final categoryCountsProvider = FutureProvider<Map<String, int>>(
  (ref) => ref.watch(productRepositoryProvider).counts(),
);

/// Categories that actually have products (all of them until the counts arrive).
final visibleCategoriesProvider = Provider<List<Category>>((ref) {
  final all = ref.watch(categoriesProvider);
  final counts = ref.watch(categoryCountsProvider).valueOrNull;
  if (counts == null) return all;
  return [
    for (final c in all)
      if ((counts[c.id] ?? 0) > 0) c,
  ];
});

/// A single product, fetched only when it isn't passed in already (deep links, resume).
final productProvider = FutureProvider.autoDispose.family<Product?, String>(
  (ref, id) => ref.watch(productRepositoryProvider).product(id),
);

/// A short horizontal row (first 12 products of a query). Each home row loads on its own.
final productsRailProvider = FutureProvider.autoDispose.family<List<Product>, ProductQuery>((ref, query) async {
  final page = await ref.watch(productRepositoryProvider).products(query, page: 1, pageSize: 12);
  return page.items;
});

class PagedState {
  const PagedState({
    this.items = const [],
    this.page = 1,
    this.totalPages = 1,
    this.total = 0,
    this.minPrice,
    this.maxPrice,
    this.loading = true,
    this.error,
  });

  /// Only the CURRENT page. Moving to another page drops these and fetches the new ones.
  final List<Product> items;
  final int page;
  final int totalPages;
  final int total;
  final double? minPrice;
  final double? maxPrice;
  final bool loading;
  final Object? error;
}

/// (query, products per page)
typedef PagedArgs = (ProductQuery, int);

/// Loads one page at a time. Auto-disposed when the screen closes, so nothing stays in memory.
class PagedProductsController extends AutoDisposeFamilyNotifier<PagedState, PagedArgs> {
  int _ticket = 0;
  bool _disposed = false;

  @override
  PagedState build(PagedArgs arg) {
    ref.onDispose(() => _disposed = true);
    Future.microtask(() => _load(1));
    return const PagedState();
  }

  Future<void> goTo(int page) => _load(page);

  Future<void> retry() => _load(state.page);

  Future<void> _load(int page) async {
    final ticket = ++_ticket; // ignore answers of older requests (fast taps on "next")
    final prev = state;
    state = PagedState(
      page: page,
      totalPages: prev.totalPages,
      total: prev.total,
      minPrice: prev.minPrice,
      maxPrice: prev.maxPrice,
    );
    try {
      final r = await ref.read(productRepositoryProvider).products(arg.$1, page: page, pageSize: arg.$2);
      if (_disposed || ticket != _ticket) return;
      state = PagedState(
        items: r.items,
        page: r.page,
        totalPages: r.totalPages,
        total: r.total,
        minPrice: r.minPrice,
        maxPrice: r.maxPrice,
        loading: false,
      );
    } catch (e) {
      if (_disposed || ticket != _ticket) return;
      state = PagedState(
        page: page,
        totalPages: prev.totalPages,
        total: prev.total,
        minPrice: prev.minPrice,
        maxPrice: prev.maxPrice,
        loading: false,
        error: e,
      );
    }
  }
}

final pagedProductsProvider =
    NotifierProvider.autoDispose.family<PagedProductsController, PagedState, PagedArgs>(PagedProductsController.new);
