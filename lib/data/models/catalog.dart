import 'dart:convert';
import 'dart:isolate';
import 'dart:math' as math;

import 'package:flutter/services.dart';

import '../../core/utils/text_utils.dart';
import 'category.dart';
import 'product.dart';

/// Immutable in-memory product catalogue (5000+ products) loaded from `assets/data/catalog.json`.
/// Parsed on a background isolate and indexed once, so the UI thread never stalls.
/// Swap [Catalog.load] for an API call when a backend exists.
class Catalog {
  Catalog({required this.categories, required this.products})
      : _productById = {for (final p in products) p.id: p},
        _categoryById = {for (final c in categories) c.id: c},
        _byCategory = _group(products),
        _searchIndex = {
          for (final p in products) p.id: '${normalizeSearch(p.nameEn)} ${normalizeSearch(p.nameAr)}',
        };

  static Future<Catalog> load() async {
    final raw = await rootBundle.loadString('assets/data/catalog.json');
    try {
      return await Isolate.run(() => Catalog.parse(raw));
    } catch (_) {
      return Catalog.parse(raw); // isolate unavailable: fall back to the main thread
    }
  }

  static Catalog parse(String raw) {
    final json = jsonDecode(raw) as Map<String, dynamic>;
    return Catalog(
      categories: [for (final c in json['categories'] as List) Category.fromJson(c as Map<String, dynamic>)],
      products: [for (final r in json['products'] as List) Product.fromRow(r as List<dynamic>)],
    );
  }

  static Map<String, List<Product>> _group(List<Product> products) {
    final map = <String, List<Product>>{};
    for (final p in products) {
      map.putIfAbsent(p.categoryId, () => []).add(p);
    }
    return map;
  }

  final List<Category> categories;
  final List<Product> products;
  final Map<String, Product> _productById;
  final Map<String, Category> _categoryById;
  final Map<String, List<Product>> _byCategory;
  final Map<String, String> _searchIndex;

  // Computed once, on first use.
  late final List<Product> _recommended = (products.where((p) => p.inStock).toList()
    ..sort((a, b) => _score(b).compareTo(_score(a))));
  late final List<Product> _deals = (products.where((p) => p.hasDiscount && p.inStock).toList()
    ..sort((a, b) => b.discountPercent.compareTo(a.discountPercent)));
  late final int dealsCount = products.where((p) => p.hasDiscount).length;
  late final Map<String, double> _startingPrice = {
    for (final e in _byCategory.entries) e.key: e.value.map((p) => p.price).reduce(math.min),
  };

  Product? product(String id) => _productById[id];
  Category? category(String id) => _categoryById[id];

  List<Product> inCategory(String categoryId) => _byCategory[categoryId] ?? const [];

  double startingPrice(String categoryId) => _startingPrice[categoryId] ?? 0;

  /// Best rated + most reviewed products that are in stock.
  List<Product> recommended({int limit = 12}) => _recommended.take(limit).toList();

  List<Product> deals({int limit = 12}) => _deals.take(limit).toList();

  /// Same sub-category first, then the rest of the category.
  List<Product> related(Product product, {int limit = 8}) {
    final others = inCategory(product.categoryId).where((p) => p.id != product.id && p.inStock);
    final same = others.where((p) => p.subId == product.subId).take(limit).toList();
    if (same.length >= limit) return same;
    return [...same, ...others.where((p) => p.subId != product.subId).take(limit - same.length)];
  }

  /// Name search (English + Arabic), all matches.
  List<Product> search(String query) {
    final q = normalizeSearch(query);
    if (q.isEmpty) return const [];
    return [
      for (final p in products)
        if (_searchIndex[p.id]!.contains(q)) p,
    ];
  }

  String describe(Product p, String lang) =>
      _categoryById[p.categoryId]?.description(lang, p.name(lang)) ?? p.name(lang);

  double _score(Product p) => p.rating * (1 + p.reviews / 500);
}
