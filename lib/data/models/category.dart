import 'package:flutter/painting.dart';

class SubCategory {
  const SubCategory({required this.id, required this.nameEn, required this.nameAr});

  final String id;
  final String nameEn;
  final String nameAr;

  String name(String lang) => lang == 'ar' ? nameAr : nameEn;
}

class Category {
  const Category({
    required this.id,
    required this.nameEn,
    required this.nameAr,
    required this.subtitleEn,
    required this.subtitleAr,
    required this.tint,
    required this.icon,
    required this.storageEn,
    required this.storageAr,
    required this.descEn,
    required this.descAr,
    required this.subs,
  });

  factory Category.fromJson(Map<String, dynamic> j) => Category(
        id: j['id'] as String,
        nameEn: j['nameEn'] as String,
        nameAr: j['nameAr'] as String,
        subtitleEn: j['subtitleEn'] as String,
        subtitleAr: j['subtitleAr'] as String,
        tint: Color(int.parse('FF${j['tint']}', radix: 16)),
        icon: j['icon'] as String,
        storageEn: j['storageEn'] as String,
        storageAr: j['storageAr'] as String,
        descEn: j['descEn'] as String,
        descAr: j['descAr'] as String,
        subs: [
          for (final s in j['subs'] as List)
            SubCategory(id: s['id'] as String, nameEn: s['en'] as String, nameAr: s['ar'] as String),
        ],
      );

  final String id;
  final String nameEn;
  final String nameAr;
  final String subtitleEn;
  final String subtitleAr;
  final Color tint;
  final String icon;
  final String storageEn;
  final String storageAr;

  /// Description template; `{n}` is replaced by the product name.
  final String descEn;
  final String descAr;
  final List<SubCategory> subs;

  String name(String lang) => lang == 'ar' ? nameAr : nameEn;
  String subtitle(String lang) => lang == 'ar' ? subtitleAr : subtitleEn;
  String storage(String lang) => lang == 'ar' ? storageAr : storageEn;
  String description(String lang, String productName) => (lang == 'ar' ? descAr : descEn).replaceAll('{n}', productName);
}
