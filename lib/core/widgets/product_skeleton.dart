import 'package:flutter/material.dart';
import 'package:flutter_animate/flutter_animate.dart';

import '../theme/app_colors.dart';

/// Grey placeholder shaped like a [ProductCard], shown while a page is loading.
class ProductSkeleton extends StatelessWidget {
  const ProductSkeleton({super.key});

  @override
  Widget build(BuildContext context) {
    final c = context.colors;
    Widget bar(double w) => Container(
          width: w,
          height: 12,
          decoration: BoxDecoration(color: c.cardAlt, borderRadius: BorderRadius.circular(6)),
        );
    return Container(
      clipBehavior: Clip.antiAlias,
      decoration: BoxDecoration(color: c.card, borderRadius: BorderRadius.circular(24), border: Border.all(color: c.line)),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Expanded(child: ColoredBox(color: c.cardAlt, child: const SizedBox.expand())),
          Padding(
            padding: const EdgeInsets.fromLTRB(12, 12, 12, 14),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [bar(110), const SizedBox(height: 8), bar(60), const SizedBox(height: 14), bar(80)],
            ),
          ),
        ],
      ),
    ).animate(onPlay: (ctrl) => ctrl.repeat(reverse: true)).fade(begin: 0.45, end: 1, duration: 800.ms);
  }
}

/// Grid of skeletons for a [CustomScrollView].
class SliverProductSkeletonGrid extends StatelessWidget {
  const SliverProductSkeletonGrid({super.key, this.count = 8});

  final int count;

  @override
  Widget build(BuildContext context) {
    return SliverPadding(
      padding: const EdgeInsets.fromLTRB(20, 4, 20, 24),
      sliver: SliverGrid(
        gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
          crossAxisCount: 2,
          mainAxisSpacing: 14,
          crossAxisSpacing: 14,
          childAspectRatio: 0.66,
        ),
        delegate: SliverChildBuilderDelegate((_, __) => const ProductSkeleton(), childCount: count),
      ),
    );
  }
}
