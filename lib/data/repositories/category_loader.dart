import 'dart:convert';

import 'package:flutter/services.dart';

import '../models/category.dart';

/// Categories (names, sub-categories, colours) are tiny and rarely change: bundled with the app.
Future<List<Category>> loadCategories() async {
  final raw = await rootBundle.loadString('assets/data/categories.json');
  final json = jsonDecode(raw) as Map<String, dynamic>;
  return [for (final c in json['categories'] as List) Category.fromJson(c as Map<String, dynamic>)];
}
