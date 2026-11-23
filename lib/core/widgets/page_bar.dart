import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import '../l10n/app_localizations.dart';
import '../theme/app_colors.dart';

/// "‹ 1 … 4 5 6 … 25 ›" page selector with "Page 5 of 25" below it.
class PageBar extends StatelessWidget {
  const PageBar({super.key, required this.page, required this.totalPages, required this.onPage, this.busy = false});

  final int page;
  final int totalPages;
  final ValueChanged<int> onPage;
  final bool busy;

  @override
  Widget build(BuildContext context) {
    if (totalPages <= 1) return const SizedBox.shrink();
    final c = context.colors;
    final rtl = Directionality.of(context) == TextDirection.rtl;

    final numbers = <int>{1, totalPages, page - 1, page, page + 1}.where((n) => n >= 1 && n <= totalPages).toList()..sort();
    final children = <Widget>[
      _Btn(
        child: Icon(rtl ? Icons.chevron_right_rounded : Icons.chevron_left_rounded, color: c.text),
        enabled: page > 1 && !busy,
        onTap: () => onPage(page - 1),
      ),
    ];
    int? last;
    for (final n in numbers) {
      if (last != null && n - last > 1) {
        children.add(Padding(
          padding: const EdgeInsets.symmetric(horizontal: 4),
          child: Text('…', style: TextStyle(color: c.muted, fontWeight: FontWeight.w800)),
        ));
      }
      children.add(_Btn(
        selected: n == page,
        enabled: !busy && n != page,
        onTap: () => onPage(n),
        child: Text(
          '$n',
          style: TextStyle(fontWeight: FontWeight.w800, color: n == page ? c.onFab : c.text),
        ),
      ));
      last = n;
    }
    children.add(_Btn(
      child: Icon(rtl ? Icons.chevron_left_rounded : Icons.chevron_right_rounded, color: c.text),
      enabled: page < totalPages && !busy,
      onTap: () => onPage(page + 1),
    ));

    return Padding(
      padding: const EdgeInsets.fromLTRB(20, 8, 20, 28),
      child: Column(
        children: [
          Wrap(alignment: WrapAlignment.center, crossAxisAlignment: WrapCrossAlignment.center, spacing: 6, runSpacing: 6, children: children),
          const SizedBox(height: 10),
          Text(context.l10n.pageOf(page, '$totalPages'), style: TextStyle(color: c.muted, fontSize: 12.5)),
        ],
      ),
    );
  }
}

class _Btn extends StatelessWidget {
  const _Btn({required this.child, required this.onTap, this.enabled = true, this.selected = false});

  final Widget child;
  final VoidCallback onTap;
  final bool enabled;
  final bool selected;

  @override
  Widget build(BuildContext context) {
    final c = context.colors;
    return GestureDetector(
      onTap: enabled
          ? () {
              HapticFeedback.selectionClick();
              onTap();
            }
          : null,
      child: AnimatedOpacity(
        opacity: enabled || selected ? 1 : 0.35,
        duration: const Duration(milliseconds: 150),
        child: Container(
          width: 42,
          height: 42,
          alignment: Alignment.center,
          decoration: BoxDecoration(
            color: selected ? c.fab : c.card,
            borderRadius: BorderRadius.circular(14),
            border: Border.all(color: selected ? c.fab : c.line),
          ),
          child: child,
        ),
      ),
    );
  }
}
