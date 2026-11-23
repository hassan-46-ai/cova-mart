import '../../core/config/app_config.dart';
import '../models/page_result.dart';
import '../models/product.dart';
import '../models/product_query.dart';

class ApiException implements Exception {
  const ApiException(this.message);

  final String message;

  @override
  String toString() => 'ApiException: $message';
}

/// Where products come from. The UI only talks to this interface:
/// [ApiProductRepository] (your server) or [LocalProductRepository] (bundled demo).
abstract class ProductRepository {
  /// ONE page of products. Nothing else is loaded.
  Future<PageResult<Product>> products(ProductQuery query, {int page = 1, int pageSize = AppConfig.pageSize});

  /// Fresh data for specific products (cart refresh, reorder).
  Future<List<Product>> byIds(List<String> ids);

  Future<Product?> product(String id);

  /// Items per category id, plus `all` and `deals`.
  Future<Map<String, int>> counts();
}
