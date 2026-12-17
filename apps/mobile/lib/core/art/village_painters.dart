import 'dart:math' as math;

import 'package:flutter/widgets.dart';

import '../design_system/mm_colors.dart';
import 'symbols.dart';

const _white = Color(0xFFFFFFFF);

Paint _fill(Color c) => Paint()..color = c;
Paint _softShadow([double blur = 6]) =>
    Paint()..color = MMColors.sombra..maskFilter = MaskFilter.blur(BlurStyle.normal, blur);

/// Casa de pueblo mexicano con techo de teja, ventana con macetero y símbolo sobre la puerta.
/// Lienzo de diseño 200x200.
class HousePainter extends CustomPainter {
  HousePainter({required this.color, required this.symbol, this.highlight = 0});
  final Color color;
  final String symbol;
  final double highlight; // 0..1 brillo cuando un objeto está encima

  @override
  void paint(Canvas canvas, Size size) {
    final s = math.min(size.width, size.height) / 200;
    canvas.save();
    canvas.translate((size.width - 200 * s) / 2, (size.height - 200 * s) / 2);
    canvas.scale(s);
    canvas.drawOval(Rect.fromCenter(center: const Offset(100, 192), width: 190, height: 14), _softShadow());
    // Muro
    final wall = RRect.fromRectAndRadius(const Rect.fromLTWH(22, 70, 156, 120), const Radius.circular(10));
    canvas.drawRRect(
        wall,
        Paint()
          ..shader = LinearGradient(
            begin: Alignment.topLeft,
            end: Alignment.bottomRight,
            colors: [MMColors.lighten(color, 0.18), color, MMColors.darken(color, 0.08)],
          ).createShader(wall.outerRect));
    if (highlight > 0) {
      canvas.drawRRect(wall.inflate(5), Paint()
        ..style = PaintingStyle.stroke
        ..strokeWidth = 8
        ..color = _white.withValues(alpha: 0.8 * highlight));
    }
    // Zócalo
    canvas.drawRect(const Rect.fromLTWH(22, 170, 156, 20), _fill(MMColors.darken(color, 0.22)));
    // Techo de teja
    final roof = Path()
      ..moveTo(10, 78)
      ..lineTo(40, 36)
      ..lineTo(160, 36)
      ..lineTo(190, 78)
      ..close();
    canvas.drawPath(roof, _fill(MMColors.terracota));
    final tile = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = 2.5
      ..color = MMColors.darken(MMColors.terracota, 0.2);
    for (var row = 0; row < 3; row++) {
      final y = 46.0 + row * 12;
      for (var x = 22.0 + row * -6; x < 180 + row * 6; x += 16) {
        canvas.drawArc(Rect.fromLTWH(x, y, 16, 10), 0, math.pi, false, tile);
      }
    }
    canvas.drawRect(const Rect.fromLTWH(8, 76, 184, 7), _fill(MMColors.darken(MMColors.terracota, 0.25)));
    // Ventana con postigos y macetero
    canvas.drawRRect(RRect.fromRectAndRadius(const Rect.fromLTWH(34, 96, 46, 40), const Radius.circular(20)), _fill(MMColors.cenoteDeep));
    canvas.drawRRect(RRect.fromRectAndRadius(const Rect.fromLTWH(38, 100, 38, 34), const Radius.circular(17)), _fill(MMColors.cielo));
    canvas.drawRect(const Rect.fromLTWH(30, 136, 54, 9), _fill(MMColors.terracota));
    for (final x in const [38.0, 50.0, 62.0, 74.0]) {
      canvas.drawCircle(Offset(x, 134), 5.5, _fill(x == 50 || x == 74 ? MMColors.rosa : MMColors.cempasuchil));
    }
    // Puerta arqueada
    final door = RRect.fromRectAndCorners(const Rect.fromLTWH(104, 108, 54, 82),
        topLeft: const Radius.circular(27), topRight: const Radius.circular(27));
    canvas.drawRRect(door, _fill(const Color(0xFF8A5A3B)));
    canvas.drawLine(const Offset(131, 112), const Offset(131, 190), Paint()
      ..strokeWidth = 2.5
      ..color = const Color(0xFF6B4329));
    canvas.drawCircle(const Offset(124, 152), 3, _fill(MMColors.cempasuchil));
    // Medallón con símbolo
    canvas.drawCircle(const Offset(131, 92), 15, _fill(_white));
    drawSymbol(canvas, symbol, const Offset(131, 92), 10, _fill(MMColors.darken(color, 0.15)));
    canvas.restore();
  }

  @override
  bool shouldRepaint(HousePainter old) => old.color != color || old.symbol != symbol || old.highlight != highlight;
}

/// Globo de fiesta con símbolo (objeto clasificable).
class BalloonPainter extends CustomPainter {
  BalloonPainter({required this.color, required this.symbol});
  final Color color;
  final String symbol;

  @override
  void paint(Canvas canvas, Size size) {
    final s = math.min(size.width, size.height) / 100;
    canvas.save();
    canvas.translate((size.width - 100 * s) / 2, (size.height - 100 * s) / 2);
    canvas.scale(s);
    canvas.drawPath(
        Path()
          ..moveTo(50, 72)
          ..quadraticBezierTo(42, 84, 52, 98),
        Paint()
          ..style = PaintingStyle.stroke
          ..strokeWidth = 2
          ..color = MMColors.cacao.withValues(alpha: 0.6));
    final body = Rect.fromCenter(center: const Offset(50, 38), width: 64, height: 72);
    canvas.drawOval(
        body,
        Paint()
          ..shader = RadialGradient(center: const Alignment(-0.4, -0.5), colors: [MMColors.lighten(color, 0.45), color, MMColors.darken(color, 0.15)], stops: const [0, 0.6, 1])
              .createShader(body));
    canvas.drawPath(
        Path()
          ..moveTo(45, 73)
          ..lineTo(55, 73)
          ..lineTo(50, 79)
          ..close(),
        _fill(MMColors.darken(color, 0.15)));
    drawSymbol(canvas, symbol, const Offset(50, 40), 14, _fill(_white.withValues(alpha: 0.92)));
    canvas.drawOval(Rect.fromCenter(center: const Offset(34, 20), width: 12, height: 18), _fill(_white.withValues(alpha: 0.5)));
    canvas.restore();
  }

  @override
  bool shouldRepaint(BalloonPainter old) => old.color != color || old.symbol != symbol;
}

/// Maceta de barro con flor de cempasúchil (objeto contable). Lienzo 100x120.
class PotPainter extends CustomPainter {
  PotPainter({this.flowerColor = MMColors.cempasuchil, this.highlighted = false});
  final Color flowerColor;
  final bool highlighted;

  @override
  void paint(Canvas canvas, Size size) {
    final s = math.min(size.width / 100, size.height / 120);
    canvas.save();
    canvas.translate((size.width - 100 * s) / 2, (size.height - 120 * s) / 2);
    canvas.scale(s);
    canvas.drawOval(Rect.fromCenter(center: const Offset(50, 116), width: 70, height: 8), _softShadow(3));
    // Tallo y hojas
    canvas.drawLine(const Offset(50, 70), const Offset(50, 36), Paint()
      ..strokeWidth = 5
      ..strokeCap = StrokeCap.round
      ..color = MMColors.jadeDeep);
    canvas.drawOval(Rect.fromCenter(center: const Offset(38, 58), width: 22, height: 10), _fill(MMColors.jade));
    canvas.drawOval(Rect.fromCenter(center: const Offset(62, 52), width: 22, height: 10), _fill(MMColors.jade));
    // Flor tipo pompón (cempasúchil)
    for (var ring = 3; ring >= 1; ring--) {
      final r = ring * 7.0;
      final n = ring * 7;
      for (var i = 0; i < n; i++) {
        final a = i * 2 * math.pi / n + ring;
        canvas.drawCircle(Offset(50, 30) + Offset(math.cos(a), math.sin(a)) * r * 0.75, 6.5,
            _fill(Color.lerp(flowerColor, MMColors.terracota, (ring - 1) * 0.12)!));
      }
    }
    canvas.drawCircle(const Offset(50, 30), 6, _fill(MMColors.lighten(flowerColor, 0.3)));
    // Maceta
    final pot = Path()
      ..moveTo(24, 76)
      ..lineTo(76, 76)
      ..lineTo(68, 114)
      ..lineTo(32, 114)
      ..close();
    canvas.drawPath(
        pot,
        Paint()
          ..shader = const LinearGradient(colors: [Color(0xFFE48A57), MMColors.terracota, Color(0xFFB85E33)])
              .createShader(const Rect.fromLTWH(24, 76, 52, 38)));
    canvas.drawRRect(RRect.fromRectAndRadius(const Rect.fromLTWH(18, 68, 64, 14), const Radius.circular(5)), _fill(const Color(0xFFC96A3B)));
    // Banda decorativa inspirada en talavera (patrón original de puntos)
    canvas.drawRect(const Rect.fromLTWH(28, 90, 44, 8), _fill(MMColors.crema));
    for (var x = 32.0; x < 70; x += 8) {
      canvas.drawCircle(Offset(x, 94), 2.4, _fill(MMColors.cenote));
    }
    if (highlighted) {
      canvas.drawCircle(const Offset(50, 60), 52, Paint()
        ..style = PaintingStyle.stroke
        ..strokeWidth = 5
        ..color = MMColors.turquesa);
    }
    canvas.restore();
  }

  @override
  bool shouldRepaint(PotPainter old) => old.flowerColor != flowerColor || old.highlighted != highlighted;
}

/// Cadena de papel picado con recortes reales (BlendMode.clear) y balanceo suave.
class PapelPicadoPainter extends CustomPainter {
  PapelPicadoPainter({this.t = 0, this.flags = 9});
  final double t;
  final int flags;
  static const _colors = [MMColors.rosa, MMColors.cempasuchil, MMColors.turquesa, MMColors.morado, MMColors.jade, MMColors.cenote];

  @override
  void paint(Canvas canvas, Size size) {
    final w = size.width / flags;
    final h = size.height;
    canvas.drawPath(
        Path()
          ..moveTo(0, 4)
          ..quadraticBezierTo(size.width / 2, 14, size.width, 4),
        Paint()
          ..style = PaintingStyle.stroke
          ..strokeWidth = 2
          ..color = MMColors.cacao.withValues(alpha: 0.5));
    for (var i = 0; i < flags; i++) {
      final sag = math.sin(i / (flags - 1) * math.pi) * 10;
      final sway = math.sin(t * 2 * math.pi + i * 0.7) * 0.05;
      canvas.save();
      canvas.translate(i * w + w / 2, 4 + sag);
      canvas.rotate(sway);
      final rect = Rect.fromLTWH(-w * 0.42, 0, w * 0.84, h * 0.86);
      canvas.saveLayer(rect.inflate(2), Paint());
      final flag = Path()
        ..moveTo(rect.left, rect.top)
        ..lineTo(rect.right, rect.top)
        ..lineTo(rect.right, rect.bottom - 8);
      // borde inferior en zigzag
      const teeth = 5;
      for (var k = teeth; k >= 0; k--) {
        final x = rect.left + rect.width * k / teeth;
        flag.lineTo(x, k.isEven ? rect.bottom - 8 : rect.bottom);
      }
      flag.close();
      canvas.drawPath(flag, _fill(_colors[i % _colors.length]));
      final cut = Paint()..blendMode = BlendMode.clear;
      final c = rect.center.translate(0, -4);
      // recortes: flor central + rombos
      drawSymbol(canvas, i.isEven ? 'star' : 'heart', c, rect.width * 0.2, cut);
      for (final dx in [-0.3, 0.3]) {
        final d = c + Offset(rect.width * dx, -rect.height * 0.25);
        canvas.drawPath(
            Path()
              ..moveTo(d.dx, d.dy - 5)
              ..lineTo(d.dx + 4, d.dy)
              ..lineTo(d.dx, d.dy + 5)
              ..lineTo(d.dx - 4, d.dy)
              ..close(),
            cut);
      }
      for (var k = 0; k < 4; k++) {
        canvas.drawCircle(Offset(rect.left + rect.width * (0.2 + k * 0.2), rect.bottom - 18), 2.4, cut);
      }
      canvas.restore();
      canvas.restore();
    }
  }

  @override
  bool shouldRepaint(PapelPicadoPainter old) => old.t != t;
}

/// Árbol de copa redonda con volumen.
void paintTree(Canvas canvas, Offset base, double scale, {Color leaf = MMColors.jade}) {
  canvas.drawOval(Rect.fromCenter(center: base, width: 70 * scale, height: 12 * scale), _softShadow(4));
  canvas.drawRRect(
      RRect.fromRectAndRadius(Rect.fromCenter(center: base.translate(0, -24 * scale), width: 14 * scale, height: 50 * scale),
          Radius.circular(6 * scale)),
      _fill(const Color(0xFF8A5A3B)));
  for (final (o, r, c) in [
    (const Offset(-20, -62), 26.0, MMColors.darken(leaf, 0.12)),
    (const Offset(20, -62), 26.0, MMColors.darken(leaf, 0.06)),
    (const Offset(0, -84), 30.0, leaf),
    (const Offset(-8, -92), 14.0, MMColors.lighten(leaf, 0.25)),
  ]) {
    canvas.drawCircle(base + o * scale, r * scale, _fill(c));
  }
}

/// Kiosco de plaza (cúpula y columnas), elemento icónico de plazas mexicanas.
void paintKiosk(Canvas canvas, Offset base, double scale) {
  final s = scale;
  canvas.drawOval(Rect.fromCenter(center: base, width: 230 * s, height: 30 * s), _softShadow(8));
  canvas.drawRRect(RRect.fromRectAndRadius(Rect.fromCenter(center: base.translate(0, -12 * s), width: 210 * s, height: 26 * s), Radius.circular(8 * s)),
      _fill(MMColors.piedra));
  for (var i = 0; i < 6; i++) {
    final x = base.dx + (-85 + i * 34) * s;
    canvas.drawRect(Rect.fromLTWH(x - 5 * s, base.dy - 110 * s, 10 * s, 86 * s), _fill(_white));
  }
  canvas.drawRect(Rect.fromLTWH(base.dx - 100 * s, base.dy - 46 * s, 200 * s, 8 * s), _fill(MMColors.jadeDeep));
  final dome = Path()
    ..moveTo(base.dx - 110 * s, base.dy - 108 * s)
    ..quadraticBezierTo(base.dx, base.dy - 200 * s, base.dx + 110 * s, base.dy - 108 * s)
    ..close();
  canvas.drawPath(
      dome,
      Paint()
        ..shader = const LinearGradient(begin: Alignment.topCenter, end: Alignment.bottomCenter, colors: [Color(0xFF4FC2A6), MMColors.jadeDeep])
            .createShader(Rect.fromLTWH(base.dx - 110 * s, base.dy - 200 * s, 220 * s, 92 * s)));
  canvas.drawRect(Rect.fromLTWH(base.dx - 112 * s, base.dy - 112 * s, 224 * s, 9 * s), _fill(MMColors.cempasuchil));
  canvas.drawCircle(base.translate(0, -160 * s), 8 * s, _fill(MMColors.cempasuchil));
}

/// Fuente de dos niveles con agua.
void paintFountain(Canvas canvas, Offset base, double s, double t) {
  canvas.drawOval(Rect.fromCenter(center: base, width: 170 * s, height: 26 * s), _softShadow(6));
  canvas.drawOval(Rect.fromCenter(center: base.translate(0, -16 * s), width: 160 * s, height: 44 * s), _fill(MMColors.piedra));
  canvas.drawOval(Rect.fromCenter(center: base.translate(0, -20 * s), width: 136 * s, height: 30 * s), _fill(MMColors.cenote));
  canvas.drawOval(Rect.fromCenter(center: base.translate(-14 * s, -24 * s), width: 50 * s, height: 8 * s), _fill(_white.withValues(alpha: 0.4)));
  canvas.drawRect(Rect.fromCenter(center: base.translate(0, -48 * s), width: 18 * s, height: 50 * s), _fill(MMColors.piedra));
  canvas.drawOval(Rect.fromCenter(center: base.translate(0, -74 * s), width: 64 * s, height: 18 * s), _fill(MMColors.piedra));
  final water = Paint()
    ..style = PaintingStyle.stroke
    ..strokeWidth = 4 * s
    ..strokeCap = StrokeCap.round
    ..color = MMColors.cielo;
  final bob = math.sin(t * 2 * math.pi) * 3 * s;
  for (final dir in [-1.0, 1.0]) {
    canvas.drawPath(
        Path()
          ..moveTo(base.dx, base.dy - 96 * s)
          ..quadraticBezierTo(base.dx + dir * 34 * s, base.dy - (116 * s + bob), base.dx + dir * 52 * s, base.dy - 26 * s),
        water);
  }
  canvas.drawCircle(base.translate(0, -98 * s), 6 * s, _fill(MMColors.cielo));
}

/// Fondo de cielo, sol cálido, nubes y colinas en capas (profundidad).
void paintSkyAndHills(Canvas canvas, Size size, double t) {
  final sky = Rect.fromLTWH(0, 0, size.width, size.height);
  canvas.drawRect(sky, Paint()
    ..shader = const LinearGradient(begin: Alignment.topCenter, end: Alignment.bottomCenter, colors: [MMColors.cieloAlto, MMColors.cielo, MMColors.crema], stops: [0, 0.45, 0.75])
        .createShader(sky));
  final sun = Offset(size.width * 0.82, size.height * 0.18);
  canvas.drawCircle(sun, size.height * 0.16, _fill(MMColors.cempasuchil.withValues(alpha: 0.18)));
  canvas.drawCircle(sun, size.height * 0.08, _fill(const Color(0xFFFFD37A)));
  final drift = t * size.width * 0.02;
  for (final (x, y, sc) in [(0.12, 0.14, 1.0), (0.42, 0.09, 0.8), (0.64, 0.2, 1.1), (0.95, 0.1, 0.7)]) {
    final c = Offset(size.width * x + drift, size.height * y);
    final r = size.height * 0.035 * sc;
    for (final o in [Offset(-r * 1.4, r * 0.3), Offset(0, -r * 0.2), Offset(r * 1.4, r * 0.3)]) {
      canvas.drawCircle(c + o, r * (o.dx == 0 ? 1.3 : 1.0), _fill(_white.withValues(alpha: 0.9)));
    }
  }
  void hill(double baseY, double amp, double phase, Color color) {
    final p = Path()..moveTo(0, size.height);
    for (var x = 0.0; x <= size.width; x += size.width / 40) {
      p.lineTo(x, baseY - math.sin(x / size.width * math.pi * 3 + phase).abs() * amp);
    }
    p
      ..lineTo(size.width, size.height)
      ..close();
    canvas.drawPath(p, _fill(color));
  }

  hill(size.height * 0.52, size.height * 0.10, 0.4, const Color(0xFFA8D8A0));
  hill(size.height * 0.60, size.height * 0.08, 1.7, const Color(0xFF8FCB7E));
  canvas.drawRect(Rect.fromLTWH(0, size.height * 0.62, size.width, size.height * 0.38), _fill(MMColors.pasto));
}

/// Ilustración "casita mexicana" usada como imagen del rompecabezas. Lienzo 300x300.
class CasitaScenePainter extends CustomPainter {
  @override
  void paint(Canvas canvas, Size size) {
    final s = math.min(size.width, size.height) / 300;
    canvas.save();
    canvas.scale(s);
    const r = Rect.fromLTWH(0, 0, 300, 300);
    canvas.drawRect(r, Paint()
      ..shader = const LinearGradient(begin: Alignment.topCenter, end: Alignment.bottomCenter, colors: [MMColors.cieloAlto, MMColors.crema]).createShader(r));
    canvas.drawCircle(const Offset(250, 50), 26, _fill(const Color(0xFFFFD37A)));
    canvas.drawRect(const Rect.fromLTWH(0, 230, 300, 70), _fill(MMColors.pasto));
    canvas.save();
    canvas.translate(50, 70);
    HousePainter(color: MMColors.morado, symbol: 'sun').paint(canvas, const Size(200, 200));
    canvas.restore();
    // Bugambilia
    for (var i = 0; i < 18; i++) {
      final a = i * 0.9;
      canvas.drawCircle(Offset(60 + math.cos(a) * 26 + i * 1.5, 128 + math.sin(a) * 22), 9, _fill(i.isEven ? MMColors.rosa : const Color(0xFFF27DB3)));
    }
    paintTree(canvas, const Offset(272, 262), 0.8);
    canvas.save();
    canvas.translate(0, 8);
    PapelPicadoPainter(flags: 6).paint(canvas, const Size(300, 44));
    canvas.restore();
    canvas.restore();
  }

  @override
  bool shouldRepaint(covariant CustomPainter oldDelegate) => false;
}
