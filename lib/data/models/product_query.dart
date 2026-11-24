import 'product_filter.dart';

/// Curated lists the server builds itself.
enum Featured { recommended, deals }

/// What to show: a category / sub-category / search text / curated list, plus sort & filters.
/// Value-equal, so it can key a provider: a different query = a new, empty page 1.
class ProductQuery {
  const ProductQuery({
    this.category,
    this.sub,
    this.q,
    this.featured,
    this.filter = const ProductFilter(),
    this.realOnly = false,
  });

  /// Screen ids from the UI: a real category id, or `deals`, `recommended`, `all`.
  factory ProductQuery.forScreen(String id, {String? sub, ProductFilter filter = const ProductFilter()}) {
    switch (id) {
      case 'deals':
        return ProductQuery(featured: Featured.deals, filter: filter);
      case 'recommended':
        return ProductQuery(featured: Featured.recommended, filter: filter);
      case 'all':
        return ProductQuery(filter: filter);
      default:
        return ProductQuery(category: id, sub: sub, filter: filter);
    }
  }

  static const recommended = ProductQuery(featured: Featured.recommended, realOnly: true);
  static const deals = ProductQuery(featured: Featured.deals, realOnly: true);

  final String? category;
  final String? sub;
  final String? q;
  final Featured? featured;
  final ProductFilter filter;

  /// Skip test duplicates (used by Home rows). The server lists real products first anyway.
  final bool realOnly;

  ProductQuery withFilter(ProductFilter f) =>
      ProductQuery(category: category, sub: sub, q: q, featured: featured, filter: f, realOnly: realOnly);
  ProductQuery withSub(String? s) =>
      ProductQuery(category: category, sub: s, q: q, featured: featured, filter: filter, realOnly: realOnly);

  @override
  bool operator ==(Object other) =>
      other is ProductQuery &&
      other.category == category &&
      other.sub == sub &&
      other.q == q &&
      other.featured == featured &&
      other.filter == filter &&
      other.realOnly == realOnly;

  @override
  int get hashCode => Object.hash(category, sub, q, featured, filter, realOnly);
}
