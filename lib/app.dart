import 'package:flutter/material.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import 'package:flutter/foundation.dart';

import 'core/l10n/app_localizations.dart';
import 'core/providers/app_providers.dart';
import 'core/providers/settings_controller.dart';
import 'core/router/app_router.dart';
import 'core/theme/app_theme.dart';

/// iOS-style bounce + no glow: feels smoother and more premium on every platform.
class CovaScrollBehavior extends MaterialScrollBehavior {
  const CovaScrollBehavior();

  @override
  ScrollPhysics getScrollPhysics(BuildContext context) =>
      const BouncingScrollPhysics(parent: AlwaysScrollableScrollPhysics());

  @override
  Widget buildOverscrollIndicator(BuildContext context, Widget child, ScrollableDetails details) => child;
}

class CovaApp extends ConsumerWidget {
  const CovaApp({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    // select(): toggling an unrelated setting (e.g. notifications) no longer
    // rebuilds the theme and the whole app.
    final locale = ref.watch(settingsProvider.select((s) => s.locale));
    final themeMode = ref.watch(settingsProvider.select((s) => s.themeMode));
    final router = ref.watch(routerProvider);

    return MaterialApp.router(
      title: 'Cova Mart',
      debugShowCheckedModeBanner: false,
      routerConfig: router,
      locale: locale,
      supportedLocales: AppLocalizations.supportedLocales,
      localizationsDelegates: const [
        AppLocalizations.delegate,
        GlobalMaterialLocalizations.delegate,
        GlobalWidgetsLocalizations.delegate,
        GlobalCupertinoLocalizations.delegate,
      ],
      theme: AppTheme.light(locale),
      darkTheme: AppTheme.dark(locale),
      themeMode: themeMode,
      builder: (context, child) => (kDebugMode && ref.watch(demoModeProvider))
          ? Banner(message: 'DEMO · NO SERVER', location: BannerLocation.topStart, child: child!)
          : child!,
      themeAnimationDuration: const Duration(milliseconds: 250),
      scrollBehavior: const CovaScrollBehavior(),
    );
  }
}
