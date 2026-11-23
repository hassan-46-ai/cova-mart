/// One page of results plus the totals needed to draw "Page 3 of 25".
class PageResult<T> {
  const PageResult({
    required this.items,
    required this.page,
    required this.pageSize,
    required this.total,
    required this.totalPages,
    this.minPrice,
    this.maxPrice,
  });

  final List<T> items;
  final int page;
  final int pageSize;
  final int total;
  final int totalPages;

  /// Cheapest / dearest price in the whole result set (for the price slider).
  final double? minPrice;
  final double? maxPrice;
}
