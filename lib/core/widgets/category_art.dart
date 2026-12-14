import 'package:flutter/material.dart';

import '../theme/app_colors.dart';
import 'category_icons.dart';

/// Category picture (`assets/categories/<id>.png`).
/// Photo categories are cropped to a rounded square (or a circle when
/// [circle] is true). Special ids `deals` and `all` keep their artwork.
/// Falls back to an icon if the file is missing.
class CategoryArt extends StatelessWidget {
  const CategoryArt({super.key, required this.id, this.cacheWidth = 320, this.circle = false, this.radius = 18});

  final String id;
  final int cacheWidth;
  final bool circle;
  final double radius;

  static const _photoIds = {
    'produce', 'dairy', 'bakery', 'coffee', 'drinks', 'snacks', 'pantry', 'frozen', 'care', 'home',
  };

  @override
  Widget build(BuildContext context) {
    final c = context.colors;
    final photo = _photoIds.contains(id);
    final image = Image.asset(
      'assets/categories/$id.png',
      fit: photo ? BoxFit.cover : BoxFit.contain,
      cacheWidth: cacheWidth,
      gaplessPlayback: true,
      errorBuilder: (_, __, ___) => Center(child: Icon(categoryIcon(id), size: 36, color: c.muted)),
    );
    if (!photo) return image;
    if (circle) {
      return DecoratedBox(
        decoration: BoxDecoration(shape: BoxShape.circle, border: Border.all(color: c.line, width: 1.5)),
        child: ClipOval(child: image),
      );
    }
    return ClipRRect(borderRadius: BorderRadius.circular(radius), child: image);
  }
}
