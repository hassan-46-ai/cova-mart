import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../data/models/product_query.dart';
import '../../features/catalog/catalog_providers.dart';
import '../l10n/app_localizations.dart';
import '../theme/app_colors.dart';
import 'product_card.dart';
import 'product_skeleton.dart';
import 'section_header.dart';

/// "Title ........ See all" + a row of products that loads by itself (one small request per row).
class AsyncProductRail extends ConsumerWidget {
  const AsyncProductRail({super.key, required this.title, required this.query, required this.onSeeAll});

  final String title;
  final ProductQuery query;
  final VoidCallback onSeeAll;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l10n = context.l10n;
    final c = context.colors;
    final async = ref.watch(productsRailProvider(query));

    final Widget body = async.when(
      data: (items) => ProductRail(products: items),
      loading: () => SizedBox(
        height: 268,
        child: ListView.separated(
          scrollDirection: Axis.horizontal,
          physics: const NeverScrollableScrollPhysics(),
          padding: const EdgeInsets.symmetric(horizontal: 20),
          itemCount: 4,
          separatorBuilder: (_, __) => const SizedBox(width: 14),
          itemBuilder: (_, __) => const SizedBox(width: 168, child: ProductSkeleton()),
        ),
      ),
      error: (_, __) => SizedBox(
        height: 120,
        child: Center(
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              Text(l10n.loadError, style: TextStyle(color: c.muted)),
              TextButton(onPressed: () => ref.invalidate(productsRailProvider(query)), child: Text(l10n.retry)),
            ],
          ),
        ),
      ),
    );

    if (async.hasValue && async.value!.isEmpty) return const SizedBox.shrink();
    return Column(
      children: [
        SectionHeader(title: title, actionLabel: l10n.seeAll, onAction: onSeeAll),
        const SizedBox(height: 12),
        body,
        const SizedBox(height: 26),
      ],
    );
  }
}
