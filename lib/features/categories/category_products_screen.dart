import 'package:cova_mart/core/theme/app_colors.dart';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../core/config/app_config.dart';
import '../../core/l10n/app_localizations.dart';
import '../../core/providers/app_providers.dart';
import '../../core/utils/formatters.dart';
import '../../core/widgets/cova_chip.dart';
import '../../core/widgets/empty_state.dart';
import '../../core/widgets/page_bar.dart';
import '../../core/widgets/pressable.dart';
import '../../core/widgets/product_card.dart';
import '../../core/widgets/product_skeleton.dart';
import '../../core/widgets/round_icon_button.dart';
import '../../data/models/category.dart';
import '../../data/models/product_filter.dart';
import '../../data/models/product_query.dart';
import '../catalog/catalog_providers.dart';
import 'filter_sheet.dart';

/// Products of a category, shown page by page (24 per page).
/// Special ids: `deals`, `recommended` and `all`. Real categories get sub-category chips.
class CategoryProductsScreen extends ConsumerStatefulWidget {
  const CategoryProductsScreen({super.key, required this.categoryId});

  final String categoryId;

  @override
  ConsumerState<CategoryProductsScreen> createState() => _CategoryProductsScreenState();
}

class _CategoryProductsScreenState extends ConsumerState<CategoryProductsScreen> {
  final _scroll = ScrollController();
  ProductFilter _filter = const ProductFilter();
  String? _sub;

  @override
  void dispose() {
    _scroll.dispose();
    super.dispose();
  }

  void _toTop({bool animated = true}) {
    if (!_scroll.hasClients) return;
    animated
        ? _scroll.animateTo(0, duration: const Duration(milliseconds: 300), curve: Curves.easeOutCubic)
        : _scroll.jumpTo(0);
  }

  void _change({ProductFilter? filter, String? sub, bool clearSub = false}) {
    setState(() {
      if (filter != null) _filter = filter;
      if (sub != null || clearSub) _sub = sub;
    });
    _toTop(animated: false);
  }

  @override
  Widget build(BuildContext context) {
    final l10n = context.l10n;
    final c = context.colors;
    final lang = context.lang;
    final category = ref.watch(categoryProvider(widget.categoryId));

    // A change of sub-category / filter = a different query = a fresh page 1 (the old page is dropped).
    final args = (ProductQuery.forScreen(widget.categoryId, sub: _sub, filter: _filter), AppConfig.pageSize);
    final paged = ref.watch(pagedProductsProvider(args));
    final pager = ref.read(pagedProductsProvider(args).notifier);

    final title = switch (widget.categoryId) {
      'deals' => l10n.hotDeals,
      'all' => l10n.allProducts,
      'recommended' => l10n.recommended,
      _ => category?.name(lang) ?? '',
    };
    final counts = ref.watch(categoryCountsProvider).valueOrNull;
    final subs = <SubCategory>[
      for (final s in category?.subs ?? const <SubCategory>[])
        if (counts == null || (counts['${category!.id}/${s.id}'] ?? 0) > 0) s,
    ];
    final active = _filter.activeCount;

    return Scaffold(
      body: SafeArea(
        child: Column(
          children: [
            Padding(
              padding: const EdgeInsets.fromLTRB(20, 8, 20, 0),
              child: Row(
                children: [
                  const AppBackButton(),
                  Expanded(
                    child: Text(
                      title,
                      textAlign: TextAlign.center,
                      style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w800),
                    ),
                  ),
                  RoundIconButton(icon: Icons.search_rounded, onTap: () => context.push('/search')),
                  const SizedBox(width: 10),
                  const CartButton(),
                ],
              ),
            ),
            if (subs.isNotEmpty) ...[
              const SizedBox(height: 14),
              SizedBox(
                height: 42,
                child: ListView.separated(
                  scrollDirection: Axis.horizontal,
                  padding: const EdgeInsets.symmetric(horizontal: 20),
                  itemCount: subs.length + 1,
                  separatorBuilder: (_, __) => const SizedBox(width: 8),
                  itemBuilder: (context, i) {
                    if (i == 0) {
                      return CovaChip(label: l10n.all, selected: _sub == null, onTap: () => _change(clearSub: true));
                    }
                    final s = subs[i - 1];
                    return CovaChip(label: s.name(lang), selected: _sub == s.id, onTap: () => _change(sub: s.id));
                  },
                ),
              ),
            ],
            const SizedBox(height: 12),
            SizedBox(
              height: 42,
              child: ListView(
                scrollDirection: Axis.horizontal,
                padding: const EdgeInsets.symmetric(horizontal: 20),
                children: [
                  Pressable(
                    onTap: () async {
                      final result = await showFilterSheet(
                        context,
                        initial: _filter,
                        minPrice: paged.minPrice ?? 0,
                        maxPrice: paged.maxPrice ?? 1000,
                      );
                      if (result != null) _change(filter: result);
                    },
                    child: Container(
                      padding: const EdgeInsets.symmetric(horizontal: 14),
                      decoration: BoxDecoration(color: c.fab, borderRadius: BorderRadius.circular(999)),
                      child: Row(
                        children: [
                          Icon(Icons.tune_rounded, size: 18, color: c.onFab),
                          const SizedBox(width: 6),
                          Text(
                            active > 0 ? '${l10n.filters} ($active)' : l10n.filters,
                            style: TextStyle(color: c.onFab, fontWeight: FontWeight.w800, fontSize: 13.5),
                          ),
                        ],
                      ),
                    ),
                  ),
                  const SizedBox(width: 8),
                  CovaChip(
                    label: l10n.sortPopular,
                    selected: _filter.sort == SortOption.popular,
                    onTap: () => _change(filter: _filter.copyWith(sort: SortOption.popular)),
                  ),
                  const SizedBox(width: 8),
                  CovaChip(
                    label: l10n.sortPriceLow,
                    selected: _filter.sort == SortOption.priceLow,
                    onTap: () => _change(filter: _filter.copyWith(sort: SortOption.priceLow)),
                  ),
                  const SizedBox(width: 8),
                  CovaChip(
                    label: l10n.sortRating,
                    selected: _filter.sort == SortOption.rating,
                    onTap: () => _change(filter: _filter.copyWith(sort: SortOption.rating)),
                  ),
                  const SizedBox(width: 8),
                  CovaChip(
                    label: l10n.onOffer,
                    selected: _filter.onlyOffers,
                    onTap: () => _change(filter: _filter.copyWith(onlyOffers: !_filter.onlyOffers)),
                  ),
                ],
              ),
            ),
            const SizedBox(height: 12),
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 22),
              child: Align(
                alignment: AlignmentDirectional.centerStart,
                child: Text(
                  paged.loading && paged.total == 0 ? ' ' : l10n.itemsCount(paged.total),
                  style: TextStyle(color: c.muted, fontWeight: FontWeight.w600),
                ),
              ),
            ),
            const SizedBox(height: 10),
            Expanded(
              child: CustomScrollView(
                controller: _scroll,
                slivers: [
                  if (paged.loading)
                    const SliverProductSkeletonGrid()
                  else if (paged.error != null)
                    SliverFillRemaining(
                      hasScrollBody: false,
                      child: EmptyState(
                        icon: Icons.cloud_off_rounded,
                        title: l10n.loadError,
                        subtitle: '',
                        actionLabel: l10n.retry,
                        onAction: pager.retry,
                      ),
                    )
                  else if (paged.items.isEmpty)
                    SliverFillRemaining(
                      hasScrollBody: false,
                      child: EmptyState(
                        icon: Icons.filter_alt_off_rounded,
                        title: l10n.noResults,
                        subtitle: l10n.noResultsFilters,
                        actionLabel: l10n.reset,
                        onAction: () {
                          setState(() {
                            _filter = const ProductFilter();
                            _sub = null;
                          });
                        },
                      ),
                    )
                  else
                    SliverProductGrid(products: paged.items),
                  SliverToBoxAdapter(
                    child: PageBar(
                      page: paged.page,
                      totalPages: paged.totalPages,
                      busy: paged.loading,
                      onPage: (n) {
                        pager.goTo(n);
                        _toTop();
                      },
                    ),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}
