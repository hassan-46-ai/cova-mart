const _unitAr = {
  'kg': 'كجم', 'g': 'جم', 'L': 'لتر', 'ml': 'مل', 'pcs': 'قطعة', 'pc': 'قطعة', 'pack': 'عبوة',
  'packs': 'عبوة', 'bags': 'كيس', 'sachets': 'ظرف', 'rolls': 'لفة', 'roll': 'لفة', 'm': 'متر',
  'sheets': 'منديل', 'sticks': 'عود', 'bunch': 'حزمة', 'bunches': 'حزم', 'capsules': 'كبسولة',
  'tablets': 'قرص',
};
final _unitCache = <String, String>{};
final _unitPattern = RegExp(r'^([\d.]+)\s*(\w+)$');

/// "500 g" -> "500 جم" (cached, so scrolling stays cheap).
String localizeUnit(String unitEn) => _unitCache.putIfAbsent(unitEn, () {
      final m = _unitPattern.firstMatch(unitEn);
      if (m == null) return unitEn;
      return '${m.group(1)} ${_unitAr[m.group(2)] ?? m.group(2)}';
    });

class Product {
  Product({
    required this.id,
    required this.categoryId,
    required this.subId,
    required this.nameEn,
    required this.nameAr,
    required this.price,
    required this.oldPrice,
    required this.unitEn,
    required this.rating,
    required this.reviews,
    required this.inStock,
    this.imageUrl,
  });

  /// From the product server / local storage.
  factory Product.fromJson(Map<String, dynamic> j) => Product(
        id: j['id'] as String,
        categoryId: j['categoryId'] as String,
        subId: j['subId'] as String,
        nameEn: j['nameEn'] as String,
        nameAr: j['nameAr'] as String,
        price: (j['price'] as num).toDouble(),
        oldPrice: (j['oldPrice'] as num?)?.toDouble(),
        unitEn: j['unitEn'] as String,
        rating: (j['rating'] as num).toDouble(),
        reviews: (j['reviews'] as num).toInt(),
        inStock: j['inStock'] as bool,
        imageUrl: j['imageUrl'] as String?,
      );

  Map<String, dynamic> toJson() => {
        'id': id,
        'categoryId': categoryId,
        'subId': subId,
        'nameEn': nameEn,
        'nameAr': nameAr,
        'price': price,
        'oldPrice': oldPrice,
        'unitEn': unitEn,
        'rating': rating,
        'reviews': reviews,
        'inStock': inStock,
        'imageUrl': imageUrl,
      };

  /// Compact catalogue row:
  /// [id, category, sub, nameEn, nameAr, price, oldPrice(0=none), unit, rating x10, reviews, inStock 1/0]
  factory Product.fromRow(List<dynamic> r) => Product(
        id: r[0] as String,
        categoryId: r[1] as String,
        subId: r[2] as String,
        nameEn: r[3] as String,
        nameAr: r[4] as String,
        price: (r[5] as num).toDouble(),
        oldPrice: (r[6] as num) > 0 ? (r[6] as num).toDouble() : null,
        unitEn: r[7] as String,
        rating: (r[8] as num) / 10,
        reviews: (r[9] as num).toInt(),
        inStock: r[10] == 1,
        imageUrl: r.length > 11 ? r[11] as String? : null,
      );

  final String id;
  final String categoryId;
  final String subId;
  final String nameEn;
  final String nameAr;
  final double price;
  final double? oldPrice;
  final String unitEn;
  final double rating;
  final int reviews;
  final bool inStock;
  final String? imageUrl;

  /// Bundled asset path for offline photos (or a URL for optional API mode).
  String get image {
    final savedPath = imageUrl?.trim() ?? '';

    if (savedPath.isNotEmpty) {
      return savedPath;
    }

    return 'assets/products/$id.jpg';
  }
  bool get hasImage {
    final savedPath = imageUrl?.trim() ?? '';

    if (savedPath.isNotEmpty) {
      return true;
    }

    return id.startsWith('tb') ||
        id == 'p00236' ||
        id == 'p00246';
  }
  bool get hasDiscount => oldPrice != null && oldPrice! > price;
  int get discountPercent => hasDiscount ? (((oldPrice! - price) / oldPrice!) * 100).round() : 0;

  String get unitAr => localizeUnit(unitEn);
  String name(String lang) => lang == 'ar' && nameAr.trim().isNotEmpty ? nameAr : nameEn;
  String unit(String lang) => lang == 'ar' ? unitAr : unitEn;
}
