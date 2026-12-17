import 'package:flutter/widgets.dart';

import '../design_system/mm_colors.dart';
import 'milo_painter.dart';
import 'symbols.dart';
import 'visual_keys.dart';
import 'village_painters.dart';

/// Registro de recursos visuales referenciables desde el contenido (JSON).
///
/// Los motores de juego NO conocen la temática: reciben claves visuales (`visual`) y las
/// resuelven aquí. Formatos de clave:
///   - `vector:<id>`        → arte vectorial dibujado en código (provisional).
///   - `vector:<id>:<arg>`  → con parámetro (p.ej. color de juego).
///   - `asset:<ruta>`       → imagen empaquetada (arte final, cuando exista).
class VisualRegistry {
  static bool exists(String key, {Set<String> bundledAssets = const {}}) =>
      VisualKeys.exists(key, bundledAssets: bundledAssets);

  static Widget build(String key, {double? width, double? height}) {
    final parts = key.split(':');
    if (parts.first == 'asset') {
      return Image.asset(key.substring(6), width: width, height: height, fit: BoxFit.contain);
    }
    final arg = parts.length > 2 ? parts[2] : null;
    final color = MMColors.gameColors[arg] ?? MMColors.rosa;
    final symbol = symbolForColor[arg] ?? 'heart';
    final CustomPainter painter = switch (parts.length > 1 ? parts[1] : '') {
      'milo' => MiloPainter(),
      'house' => HousePainter(color: color, symbol: symbol),
      'balloon' => BalloonPainter(color: color, symbol: symbol),
      'pot' => PotPainter(),
      'casita' => CasitaScenePainter(),
      _ => throw ArgumentError('Recurso visual inexistente: $key'),
    };
    return CustomPaint(size: Size(width ?? 100, height ?? 100), painter: painter);
  }
}
