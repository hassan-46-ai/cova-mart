import 'dart:convert';

import 'package:http/http.dart' as http;

import '../../core/config/app_config.dart';
import '../models/page_result.dart';
import '../models/product.dart';
import '../models/product_filter.dart';
import '../models/product_query.dart';
import 'product_repository.dart';

/// Talks to the Cova product server (see `server/app.py`).
class ApiProductRepository implements ProductRepository {
  ApiProductRepository(String baseUrl, {http.Client? client})
      : _base = baseUrl.endsWith('/') ? baseUrl.substring(0, baseUrl.length - 1) : baseUrl,
        _client = client ?? http.Client();

  final String _base;
  final http.Client _client;
  static const _timeout = Duration(seconds: 15);

  Future<dynamic> _get(String path, [Map<String, String>? query]) async {
    final uri = Uri.parse('$_base$path').replace(queryParameters: query);
    try {
      final res = await _client.get(uri, headers: const {'Accept': 'application/json'}).timeout(_timeout);
      if (res.statusCode == 404) return null;
      if (res.statusCode != 200) throw ApiException('HTTP ${res.statusCode}');
      return jsonDecode(utf8.decode(res.bodyBytes));
    } on ApiException {
      rethrow;
    } catch (e) {
      throw ApiException('$e');
    }
  }

  @override
  Future<PageResult<Product>> products(ProductQuery query, {int page = 1, int pageSize = AppConfig.pageSize}) async {
    final f = query.filter;
    final text = query.q?.trim() ?? '';
    final json = await _get('/products', {
      'page': '$page',
      'page_size': '$pageSize',
      'sort': f.sort.api,
      if (query.category != null) 'category': query.category!,
      if (query.sub != null) 'sub': query.sub!,
      if (text.isNotEmpty) 'q': text,
      if (query.featured != null) 'featured': query.featured!.name,
      if (query.realOnly) 'real_only': '1',
      if (f.onlyOffers) 'offers': '1',
      if (f.minRating > 0) 'min_rating': '${f.minRating}',
      if (f.priceRange != null) 'min_price': '${f.priceRange!.start}',
      if (f.priceRange != null) 'max_price': '${f.priceRange!.end}',
    }) as Map<String, dynamic>;
    return PageResult(
      items: [for (final p in json['items'] as List) Product.fromJson(p as Map<String, dynamic>)],
      page: (json['page'] as num).toInt(),
      pageSize: (json['pageSize'] as num).toInt(),
      total: (json['total'] as num).toInt(),
      totalPages: (json['totalPages'] as num).toInt(),
      minPrice: (json['minPrice'] as num?)?.toDouble(),
      maxPrice: (json['maxPrice'] as num?)?.toDouble(),
    );
  }

  @override
  Future<List<Product>> byIds(List<String> ids) async {
    if (ids.isEmpty) return const [];
    final json = await _get('/products', {'ids': ids.join(',')}) as Map<String, dynamic>;
    return [for (final p in json['items'] as List) Product.fromJson(p as Map<String, dynamic>)];
  }

  @override
  Future<Product?> product(String id) async {
    final json = await _get('/products/${Uri.encodeComponent(id)}');
    return json == null ? null : Product.fromJson(json as Map<String, dynamic>);
  }

  @override
  Future<Map<String, int>> counts() async {
    final json = await _get('/counts') as Map<String, dynamic>;
    return json.map((k, v) => MapEntry(k, (v as num).toInt()));
  }
}
