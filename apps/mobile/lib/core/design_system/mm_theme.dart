import 'package:material_ui/material_ui.dart';

import 'mm_colors.dart';

abstract final class MMType {
  static const display = 'Baloo2';
  static const body = 'Nunito';
}

ThemeData buildMMTheme() {
  final scheme = ColorScheme.fromSeed(
    seedColor: MMColors.rosa,
    primary: MMColors.rosa,
    secondary: MMColors.turquesa,
    surface: MMColors.crema,
  );
  const textColor = MMColors.cacao;
  return ThemeData(
    useMaterial3: true,
    colorScheme: scheme,
    scaffoldBackgroundColor: MMColors.crema,
    fontFamily: MMType.body,
    textTheme: const TextTheme(
      displayLarge: TextStyle(fontFamily: MMType.display, fontWeight: FontWeight.w800, color: textColor, height: 1.0),
      displayMedium: TextStyle(fontFamily: MMType.display, fontWeight: FontWeight.w800, color: textColor, height: 1.05),
      headlineMedium: TextStyle(fontFamily: MMType.display, fontWeight: FontWeight.w700, color: textColor),
      titleLarge: TextStyle(fontFamily: MMType.display, fontWeight: FontWeight.w700, color: textColor),
      titleMedium: TextStyle(fontFamily: MMType.body, fontWeight: FontWeight.w800, color: textColor),
      bodyLarge: TextStyle(fontFamily: MMType.body, fontWeight: FontWeight.w600, color: textColor, fontSize: 18),
      bodyMedium: TextStyle(fontFamily: MMType.body, fontWeight: FontWeight.w600, color: textColor, fontSize: 16),
      labelLarge: TextStyle(fontFamily: MMType.body, fontWeight: FontWeight.w800, color: textColor),
    ),
    pageTransitionsTheme: const PageTransitionsTheme(builders: {
      TargetPlatform.android: FadeForwardsPageTransitionsBuilder(),
      TargetPlatform.iOS: FadeForwardsPageTransitionsBuilder(),
    }),
  );
}

/// Tamaños mínimos táctiles (ver DESIGN_SYSTEM.md): niños 3-4 años → ≥ 72 dp.
abstract final class MMSizes {
  static const kidTarget = 88.0;
  static const kidTargetMin = 72.0;
  static const parentTarget = 48.0;
  static const radius = 28.0;
}
