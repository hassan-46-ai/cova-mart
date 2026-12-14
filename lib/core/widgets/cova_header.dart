import 'package:flutter/material.dart';

import '../theme/app_colors.dart';

/// Black rounded header block with a soft cyan glow (the design's blue header).
class CovaHeader extends StatelessWidget {
  const CovaHeader({super.key, required this.child, this.bottomPadding = 26});

  final Widget child;
  final double bottomPadding;

  @override
  Widget build(BuildContext context) {
    final top = MediaQuery.paddingOf(context).top;
    return Container(
      width: double.infinity,
      padding: EdgeInsets.fromLTRB(20, top + 14, 20, bottomPadding),
      decoration: BoxDecoration(
        borderRadius: const BorderRadius.vertical(bottom: Radius.circular(34)),
        gradient: LinearGradient(
          begin: AlignmentDirectional.topStart,
          end: AlignmentDirectional.bottomEnd,
          colors: const [AppColors.teal, Color(0xFF0A0C0C)],
        ),
      ),
      child: DefaultTextStyle.merge(
        style: const TextStyle(color: Colors.white),
        child: child,
      ),
    );
  }
}
