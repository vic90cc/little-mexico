import 'dart:math' as math;

import 'package:flutter/widgets.dart';

import '../design_system/mm_colors.dart';
import 'milo_painter.dart';
import 'village_painters.dart';

/// Estampa del pasaporte: borde perforado tipo timbre postal + ilustración.
class StampPainter extends CustomPainter {
  StampPainter({required this.art, required this.color, this.collected = true});

  /// Clave de arte interno: milo | house | casita | pot | balloon
  final String art;
  final Color color;
  final bool collected;

  @override
  void paint(Canvas canvas, Size size) {
    final s = math.min(size.width, size.height);
    final rect = Rect.fromCenter(center: size.center(Offset.zero), width: s * 0.92, height: s * 0.92);
    if (!collected) {
      // Silueta suave "por descubrir": sin candado, sin mensaje comercial.
      final dash = Paint()
        ..style = PaintingStyle.stroke
        ..strokeWidth = 4
        ..color = MMColors.cacao.withValues(alpha: 0.18);
      canvas.drawRRect(RRect.fromRectAndRadius(rect, Radius.circular(s * 0.12)), dash);
      canvas.drawCircle(rect.center, s * 0.18, Paint()..color = MMColors.cacao.withValues(alpha: 0.08));
      return;
    }
    canvas.drawRRect(RRect.fromRectAndRadius(rect.shift(const Offset(0, 4)), Radius.circular(s * 0.06)),
        Paint()..color = MMColors.sombra..maskFilter = const MaskFilter.blur(BlurStyle.normal, 5));
    // Borde perforado
    final paper = Path()..addRect(rect);
    final holes = Path();
    const n = 9;
    for (var i = 0; i <= n; i++) {
      final f = i / n;
      for (final p in [
        Offset(rect.left + rect.width * f, rect.top),
        Offset(rect.left + rect.width * f, rect.bottom),
        Offset(rect.left, rect.top + rect.height * f),
        Offset(rect.right, rect.top + rect.height * f),
      ]) {
        holes.addOval(Rect.fromCircle(center: p, radius: s * 0.028));
      }
    }
    canvas.drawPath(Path.combine(PathOperation.difference, paper, holes), Paint()..color = const Color(0xFFFFFFFF));
    final inner = rect.deflate(s * 0.08);
    canvas.drawRRect(RRect.fromRectAndRadius(inner, Radius.circular(s * 0.05)),
        Paint()..shader = RadialGradient(colors: [MMColors.lighten(color, 0.55), MMColors.lighten(color, 0.2)]).createShader(inner));
    canvas.save();
    canvas.clipRRect(RRect.fromRectAndRadius(inner, Radius.circular(s * 0.05)));
    canvas.translate(inner.left, inner.top);
    final art = inner.size;
    switch (this.art) {
      case 'milo':
        MiloPainter(pose: MiloPose.cheer).paint(canvas, art);
      case 'house':
        HousePainter(color: MMColors.rosa, symbol: 'heart').paint(canvas, art);
      case 'casita':
        CasitaScenePainter().paint(canvas, art);
      case 'pot':
        PotPainter().paint(canvas, art);
      default:
        BalloonPainter(color: color, symbol: 'star').paint(canvas, art);
    }
    canvas.restore();
    canvas.drawRRect(RRect.fromRectAndRadius(inner, Radius.circular(s * 0.05)), Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = 3
      ..color = MMColors.darken(color, 0.1));
  }

  @override
  bool shouldRepaint(StampPainter old) => old.art != art || old.collected != collected || old.color != color;
}
