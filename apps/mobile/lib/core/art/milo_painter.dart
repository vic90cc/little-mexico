import 'dart:math' as math;

import 'package:flutter/widgets.dart';

import '../design_system/mm_colors.dart';

/// Expresiones/poses soportadas de Milo (ver docs/CHARACTER_BIBLE.md).
enum MiloPose { happy, cheer, wave, curious }

/// Milo, el ajolote explorador. Arte vectorial ORIGINAL dibujado en código.
/// Estado: PROVISIONAL (asset_id: char_milo_vector_v1). Se sustituirá por ilustración final
/// manteniendo proporciones: cabeza 1.45x el ancho del cuerpo, 3 branquias por lado.
class MiloPainter extends CustomPainter {
  MiloPainter({this.pose = MiloPose.happy, this.t = 0, this.blink = 0, this.scarf = MMColors.turquesa});

  /// Color de la pañoleta: identifica visualmente cada perfil infantil (sin texto).
  final Color scarf;

  final MiloPose pose;

  /// Fase de animación 0..1 (balanceo de branquias, respiración).
  final double t;

  /// 0 = ojos abiertos, 1 = cerrados.
  final double blink;

  static const _pink = Color(0xFFFF9EC4);
  static const _pinkLight = Color(0xFFFFD0E2);
  static const _pinkDeep = Color(0xFFF06AA2);
  static const _gill = Color(0xFFE2407F);
  static const _gillTip = Color(0xFFFF7FB0);
  static const _outline = Color(0xFFB83A72);
  static const _eye = Color(0xFF3A2230);

  @override
  void paint(Canvas canvas, Size size) {
    // Lienzo de diseño 200x220.
    final s = math.min(size.width / 200, size.height / 220);
    canvas.save();
    canvas.translate((size.width - 200 * s) / 2, (size.height - 220 * s) / 2);
    canvas.scale(s);

    final breathe = math.sin(t * 2 * math.pi) * 1.5;
    final outline = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = 3
      ..color = _outline.withValues(alpha: 0.55);

    // Sombra en el piso
    canvas.drawOval(Rect.fromCenter(center: const Offset(100, 207), width: 120, height: 18),
        Paint()..color = MMColors.sombra..maskFilter = const MaskFilter.blur(BlurStyle.normal, 4));

    // Cola
    final tail = Path()
      ..moveTo(130, 175)
      ..cubicTo(175, 170, 190, 140, 182 + math.sin(t * 2 * math.pi) * 4, 118)
      ..cubicTo(178, 150, 160, 188, 128, 196)
      ..close();
    canvas.drawPath(tail, Paint()..color = _pinkDeep);
    canvas.drawPath(tail, outline);
    // Aleta dorsal translúcida de la cola
    canvas.drawPath(
        Path()
          ..moveTo(150, 170)
          ..quadraticBezierTo(190, 150, 184, 116)
          ..quadraticBezierTo(178, 146, 150, 170),
        Paint()..color = _pinkLight.withValues(alpha: 0.7));

    // Cuerpo
    final bodyRect = Rect.fromCenter(center: Offset(100, 160 - breathe / 2), width: 104, height: 88 + breathe);
    canvas.drawOval(
        bodyRect,
        Paint()
          ..shader = const LinearGradient(begin: Alignment.topCenter, end: Alignment.bottomCenter, colors: [_pink, _pinkDeep])
              .createShader(bodyRect));
    canvas.drawOval(bodyRect, outline);
    // Pancita
    canvas.drawOval(Rect.fromCenter(center: Offset(100, 168 - breathe / 2), width: 58, height: 50),
        Paint()..color = _pinkLight.withValues(alpha: 0.85));

    // Patitas
    final foot = Paint()..color = _pinkDeep;
    canvas.drawOval(Rect.fromCenter(center: const Offset(76, 201), width: 30, height: 14), foot);
    canvas.drawOval(Rect.fromCenter(center: const Offset(124, 201), width: 30, height: 14), foot);

    // Pañoleta de explorador (identidad de Milo)
    final scarfPath = Path()
      ..moveTo(62, 124)
      ..quadraticBezierTo(100, 142, 138, 124)
      ..lineTo(134, 136)
      ..quadraticBezierTo(100, 154, 66, 136)
      ..close();
    canvas.drawPath(scarfPath, Paint()..color = scarf);
    final knot = Path()
      ..moveTo(92, 140)
      ..lineTo(100, 162)
      ..lineTo(108, 140)
      ..close();
    canvas.drawPath(knot, Paint()..color = MMColors.darken(scarf, 0.12));
    final dot = Paint()..color = scarf == MMColors.cempasuchil ? MMColors.rosa : MMColors.cempasuchil;
    for (final o in const [Offset(76, 132), Offset(100, 141), Offset(124, 132)]) {
      canvas.drawCircle(o, 3, dot);
    }

    // Brazos
    _arms(canvas, outline);

    // Branquias (detrás de la cabeza)
    final sway = math.sin(t * 2 * math.pi) * 0.08;
    for (var i = 0; i < 3; i++) {
      final base = [const Offset(42, 72), const Offset(36, 92), const Offset(42, 112)][i];
      final angle = [-2.35, -2.9, 2.75][i] + sway * (i.isEven ? 1 : -1);
      _gillAt(canvas, base, angle, 40 - i * 3.0);
      _gillAt(canvas, Offset(200 - base.dx, base.dy), math.pi - angle, 40 - i * 3.0);
    }

    // Cabeza
    final headRect = Rect.fromCenter(center: const Offset(100, 92), width: 150, height: 112);
    canvas.drawOval(
        headRect,
        Paint()
          ..shader = const RadialGradient(center: Alignment(-0.3, -0.5), radius: 1.0, colors: [_pinkLight, _pink, _pinkDeep], stops: [0, 0.55, 1])
              .createShader(headRect));
    canvas.drawOval(headRect, outline);
    // Brillo superior (volumen 3D)
    canvas.drawArc(Rect.fromCenter(center: const Offset(88, 70), width: 80, height: 40), math.pi * 1.1, math.pi * 0.55, false,
        Paint()
          ..style = PaintingStyle.stroke
          ..strokeCap = StrokeCap.round
          ..strokeWidth = 7
          ..color = const Color(0xFFFFFFFF).withValues(alpha: 0.55));
    // Pecas
    final freckle = Paint()..color = _pinkDeep.withValues(alpha: 0.35);
    for (final o in const [Offset(112, 52), Offset(122, 58), Offset(116, 63)]) {
      canvas.drawCircle(o, 2.6, freckle);
    }

    // Ojos
    final eyeH = 26 * (1 - blink * 0.9);
    for (final cx in const [70.0, 130.0]) {
      final eyeRect = Rect.fromCenter(center: Offset(cx, 92), width: 26, height: eyeH);
      canvas.drawOval(eyeRect, Paint()..color = _eye);
      if (blink < 0.5) {
        canvas.drawCircle(Offset(cx - 4, 86), 5, Paint()..color = const Color(0xFFFFFFFF));
        canvas.drawCircle(Offset(cx + 5, 97), 2.2, Paint()..color = const Color(0xFFFFFFFF));
      }
    }
    if (pose == MiloPose.curious) {
      final brow = Paint()
        ..style = PaintingStyle.stroke
        ..strokeCap = StrokeCap.round
        ..strokeWidth = 3.5
        ..color = _outline;
      canvas.drawArc(Rect.fromCenter(center: const Offset(130, 74), width: 22, height: 10), math.pi * 1.1, math.pi * 0.8, false, brow);
    }
    // Mejillas
    final blush = Paint()..color = const Color(0xFFFF6FA5).withValues(alpha: 0.45);
    canvas.drawOval(Rect.fromCenter(center: const Offset(52, 112), width: 24, height: 13), blush);
    canvas.drawOval(Rect.fromCenter(center: const Offset(148, 112), width: 24, height: 13), blush);

    // Boca
    if (pose == MiloPose.cheer) {
      final mouth = Path()
        ..moveTo(84, 110)
        ..quadraticBezierTo(100, 134, 116, 110)
        ..close();
      canvas.drawPath(mouth, Paint()..color = const Color(0xFF8A2350));
      canvas.drawOval(Rect.fromCenter(center: const Offset(100, 122), width: 14, height: 8), Paint()..color = const Color(0xFFFF8FB0));
    } else {
      canvas.drawArc(Rect.fromCenter(center: const Offset(100, 106), width: 40, height: 18), 0.15, math.pi - 0.3, false,
          Paint()
            ..style = PaintingStyle.stroke
            ..strokeCap = StrokeCap.round
            ..strokeWidth = 3.5
            ..color = const Color(0xFF8A2350));
    }
    canvas.restore();
  }

  void _gillAt(Canvas canvas, Offset base, double angle, double len) {
    final dir = Offset(math.cos(angle), math.sin(angle));
    final tip = base + dir * len;
    final stalk = Paint()
      ..style = PaintingStyle.stroke
      ..strokeCap = StrokeCap.round
      ..strokeWidth = 9
      ..shader = LinearGradient(colors: const [_gill, _gillTip]).createShader(Rect.fromPoints(base, tip));
    canvas.drawLine(base, tip, stalk);
    // Frondas plumosas
    final frond = Paint()..color = _gillTip;
    for (var k = 1; k <= 3; k++) {
      final p = base + dir * (len * k / 3.4);
      final n = Offset(-dir.dy, dir.dx);
      canvas.drawCircle(p + n * 6, 4.2, frond);
      canvas.drawCircle(p - n * 6, 4.2, frond);
    }
    canvas.drawCircle(tip, 6, Paint()..color = _gillTip);
  }

  void _arms(Canvas canvas, Paint outline) {
    final arm = Paint()..color = _pinkDeep;
    void limb(Offset from, Offset to) {
      canvas.drawLine(from, to, Paint()
        ..strokeWidth = 16
        ..strokeCap = StrokeCap.round
        ..color = _pinkDeep);
      canvas.drawCircle(to, 9, arm);
      // dedos
      for (var i = -1; i <= 1; i++) {
        canvas.drawCircle(to + Offset(i * 5.0, -6), 3.2, Paint()..color = _pink);
      }
    }

    switch (pose) {
      case MiloPose.cheer:
        limb(const Offset(58, 150), const Offset(34, 118));
        limb(const Offset(142, 150), const Offset(166, 118));
      case MiloPose.wave:
        limb(const Offset(58, 155), const Offset(46, 182));
        limb(const Offset(142, 150), Offset(170, 118 + math.sin(t * 4 * math.pi) * 6));
      case MiloPose.happy || MiloPose.curious:
        limb(const Offset(58, 155), const Offset(46, 182));
        limb(const Offset(142, 155), const Offset(154, 182));
    }
  }

  @override
  bool shouldRepaint(MiloPainter old) => old.t != t || old.pose != pose || old.blink != blink || old.scarf != scarf;
}
