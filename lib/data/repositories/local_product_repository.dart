
import 'dart:math' as math;

import '../../core/config/app_config.dart';
import '../models/catalog.dart';
import '../models/page_result.dart';
import '../models/product.dart';
import '../models/product_query.dart';
import 'product_repository.dart';

class LocalProductRepository implements ProductRepository {
  LocalProductRepository(this._catalog);

  final Catalog _catalog;

  @override
  Future<PageResult<Product>> products(
      ProductQuery query, {
        int page = 1,
        int pageSize = AppConfig.pageSize,
      }) async {
    Iterable<Product> base;

    final text = query.q?.trim() ?? '';

    if (text.isNotEmpty) {
      base = _catalog.search(text);
    } else if (query.featured == Featured.deals) {
      base = _catalog.deals(limit: _catalog.products.length);
    } else if (query.featured == Featured.recommended) {
      base = _catalog.recommended(limit: _catalog.products.length);
    } else if (query.category != null) {
      base = _catalog.inCategory(query.category!);
    } else {
      base = _catalog.products;
    }

    if (query.category != null) {
      base = base.where((p) => p.categoryId == query.category);
    }

    if (query.sub != null) {
      base = base.where((p) => p.subId == query.sub);
    }

    final scope = base.toList();

    // Featured homepage sections: products with images only.
    if (query.featured != null) {
      scope.removeWhere((p) => !p.hasImage);
    }

    final filter = query.filter;

    // Preserve curated ordering for featured sections.
    final curated =
        query.featured != null && filter.sort.name == 'popular';

    var all = filter.apply(scope, sorted: !curated);

    // Category and general product lists: images first.
    // Apply this after filtering so the selected sort cannot undo it.
    if (query.featured == null) {
      all = [
        ...all.where((p) => p.hasImage),
        ...all.where((p) => !p.hasImage),
      ];
    }

    final totalPages = math.max(1, (all.length / pageSize).ceil());
    final p = page.clamp(1, totalPages).toInt();
    final from = (p - 1) * pageSize;

    return PageResult(
      items: all.sublist(from, math.min(all.length, from + pageSize)),
      page: p,
      pageSize: pageSize,
      total: all.length,
      totalPages: totalPages,
      minPrice: scope.isEmpty
          ? null
          : scope.map((x) => x.price).reduce(math.min),
      maxPrice: scope.isEmpty
          ? null
          : scope.map((x) => x.price).reduce(math.max),
    );
  }

  @override
  Future<List<Product>> byIds(List<String> ids) async => [
    for (final id in ids)
      if (_catalog.product(id) != null) _catalog.product(id)!,
  ];

  @override
  Future<Product?> product(String id) async => _catalog.product(id);

  @override
  Future<Map<String, int>> counts() async => {
    for (final c in _catalog.categories)
      c.id: _catalog.inCategory(c.id).length,
    for (final c in _catalog.categories)
      for (final s in c.subs)
        '${c.id}/${s.id}': _catalog
            .inCategory(c.id)
            .where((p) => p.subId == s.id)
            .length,
    'all': _catalog.products.length,
    'deals': _catalog.dealsCount,
  };
}
