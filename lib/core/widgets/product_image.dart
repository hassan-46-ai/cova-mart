import 'package:cached_network_image/cached_network_image.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';

import '../theme/app_colors.dart';
import 'category_icons.dart';

// Disk caching is used only on phones.
bool get _phoneCache =>
    !kIsWeb &&
        (defaultTargetPlatform == TargetPlatform.android ||
            defaultTargetPlatform == TargetPlatform.iOS);

// Background for product packshots.
const _photoBackground = Color(0xFFF5F7F8);

class ProductImage extends StatelessWidget {
  const ProductImage({
    super.key,
    required this.path,
    required this.categoryId,
    this.cacheWidth = 420,
  });

  final String path;
  final String categoryId;

  // Decode width in pixels. Small tiles do not need full-size photos.
  final int cacheWidth;

  @override
  Widget build(BuildContext context) {
    // Load bundled product images first.
    // This works offline and does not require a server.
    if (path.startsWith('assets/')) {
      return ColoredBox(
        color: _photoBackground,
        child: LayoutBuilder(
          builder: (context, constraints) {
            final side = constraints.biggest.shortestSide;
            final padding = side.isFinite ? side * 0.07 : 8.0;

            return Padding(
              padding: EdgeInsets.all(padding),
              child: Image.asset(
                path,
                fit: BoxFit.contain,
                width: double.infinity,
                height: double.infinity,
                cacheWidth: cacheWidth,
                filterQuality: FilterQuality.medium,
                errorBuilder: (_, error, __) {
                  debugPrint(
                    'Cova: local photo failed to load: $path -> $error',
                  );
                  return ImagePlaceholder(categoryId: categoryId);
                },
              ),
            );
          },
        ),
      );
    }

    // Show a placeholder if no local path or network URL is available.
    if (!path.startsWith('http')) {
      return ImagePlaceholder(categoryId: categoryId);
    }

    // Optional network-image support for future API mode.
    return ColoredBox(
      color: _photoBackground,
      child: LayoutBuilder(
        builder: (context, constraints) {
          final side = constraints.biggest.shortestSide;
          final padding = side.isFinite ? side * 0.07 : 8.0;

          return Padding(
            padding: EdgeInsets.all(padding),
            child: _phoneCache
                ? CachedNetworkImage(
              imageUrl: path,
              fit: BoxFit.contain,
              width: double.infinity,
              height: double.infinity,
              memCacheWidth: cacheWidth,
              filterQuality: FilterQuality.medium,
              fadeInDuration: const Duration(milliseconds: 220),
              fadeOutDuration: Duration.zero,
              placeholder: (_, __) => const SizedBox.expand(),
              errorWidget: (_, url, error) {
                debugPrint(
                  'Cova: photo failed to load: $url -> $error',
                );
                return ImagePlaceholder(categoryId: categoryId);
              },
            )
                : Image.network(
              path,
              fit: BoxFit.contain,
              width: double.infinity,
              height: double.infinity,
              cacheWidth: cacheWidth,
              filterQuality: FilterQuality.medium,
              frameBuilder: (context, child, frame, sync) {
                return sync
                    ? child
                    : AnimatedOpacity(
                  opacity: frame == null ? 0 : 1,
                  duration: const Duration(milliseconds: 220),
                  child: child,
                );
              },
              errorBuilder: (_, error, __) {
                debugPrint(
                  'Cova: photo failed to load: $path -> $error',
                );
                return ImagePlaceholder(categoryId: categoryId);
              },
            ),
          );
        },
      ),
    );
  }
}

class ImagePlaceholder extends StatelessWidget {
  const ImagePlaceholder({
    super.key,
    required this.categoryId,
  });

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
          final iconSize = (side.isFinite ? side * 0.26 : 34.0)
              .clamp(12.0, 40.0)
              .toDouble();

          return Center(
            child: Container(
              padding: EdgeInsets.all(iconSize * 0.45),
              decoration: BoxDecoration(
                shape: BoxShape.circle,
                color: c.card.withAlpha(150),
              ),
              child: Icon(
                categoryIcon(categoryId),
                size: iconSize,
                color: c.muted.withAlpha(170),
              ),
            ),
          );
        },
      ),
    );
  }
}