import 'package:cached_network_image/cached_network_image.dart';
import 'package:flutter/material.dart';

import '../theme/app_colors.dart';
import 'category_icons.dart';

/// Studio-style tile behind transparent packshots (packaging is designed for light backgrounds).
const _photoBackground = Color(0xFFF5F7F8);

/// Product packshot loaded from the server's URL (disk-cached), shown whole (never cropped) and centred on a clean
/// light tile, like a grocery app. While a photo is missing it shows a neutral tile, so the UI never breaks.
class ProductImage extends StatelessWidget {
  const ProductImage({
    super.key,
    required this.path,
    required this.categoryId,
    this.cacheWidth = 420,
  });

  final String path;
  final String categoryId;

  /// Decode width in pixels. Small tiles never need the full-size photo.
  final int cacheWidth;

  @override
  Widget build(BuildContext context) {
    if (!path.startsWith('http')) return ImagePlaceholder(categoryId: categoryId);

    return ColoredBox(
      color: _photoBackground,
      child: LayoutBuilder(
        builder: (context, constraints) {
          final side = constraints.biggest.shortestSide;
          final padding = side.isFinite ? side * 0.07 : 8.0;
          return Padding(
            padding: EdgeInsets.all(padding),
            child: CachedNetworkImage(
              imageUrl: path,
              fit: BoxFit.contain,
              width: double.infinity,
              height: double.infinity,
              memCacheWidth: cacheWidth,
              filterQuality: FilterQuality.medium,
              fadeInDuration: const Duration(milliseconds: 220),
              fadeOutDuration: Duration.zero,
              placeholder: (_, __) => const SizedBox.expand(),
              errorWidget: (_, __, ___) => ImagePlaceholder(categoryId: categoryId),
            ),
          );
        },
      ),
    );
  }
}

class ImagePlaceholder extends StatelessWidget {
  const ImagePlaceholder({super.key, required this.categoryId});

  final String categoryId;

  @override
  Widget build(BuildContext context) {
    final c = context.colors;
    return DecoratedBox(
      decoration: BoxDecoration(
        gradient: LinearGradient(
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
          colors: [c.cardAlt, c.line],
        ),
      ),
      child: LayoutBuilder(
        builder: (context, constraints) {
          final side = constraints.biggest.shortestSide;
          final iconSize = (side.isFinite ? side * 0.26 : 34.0).clamp(12.0, 40.0).toDouble();
          return Center(
            child: Container(
              padding: EdgeInsets.all(iconSize * 0.45),
              decoration: BoxDecoration(shape: BoxShape.circle, color: c.card.withAlpha(150)),
              child: Icon(categoryIcon(categoryId), size: iconSize, color: c.muted.withAlpha(170)),
            ),
          );
        },
      ),
    );
  }
}
