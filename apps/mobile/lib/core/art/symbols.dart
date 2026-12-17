import 'dart:math' as math;
import 'dart:ui';

/// Símbolos que acompañan a cada color (accesibilidad: el color nunca es la única pista).
const symbolForColor = <String, String>{
  'pink': 'heart',
  'turquoise': 'drop',
  'yellow': 'sun',
  'green': 'leaf',
  'blue': 'star',
  'purple': 'moon',
};

void drawSymbol(Canvas canvas, String symbol, Offset c, double r, Paint paint) {
  switch (symbol) {
    case 'heart':
      final p = Path()
        ..moveTo(c.dx, c.dy + r * 0.85)
        ..cubicTo(c.dx - r * 1.3, c.dy - r * 0.1, c.dx - r * 0.55, c.dy - r * 1.05, c.dx, c.dy - r * 0.35)
        ..cubicTo(c.dx + r * 0.55, c.dy - r * 1.05, c.dx + r * 1.3, c.dy - r * 0.1, c.dx, c.dy + r * 0.85)
        ..close();
      canvas.drawPath(p, paint);
    case 'drop':
      final p = Path()
        ..moveTo(c.dx, c.dy - r)
        ..quadraticBezierTo(c.dx + r * 0.95, c.dy + r * 0.1, c.dx, c.dy + r * 0.9)
        ..quadraticBezierTo(c.dx - r * 0.95, c.dy + r * 0.1, c.dx, c.dy - r)
        ..close();
      canvas.drawPath(p, paint);
    case 'sun':
      canvas.drawCircle(c, r * 0.5, paint);
      for (var i = 0; i < 8; i++) {
        final a = i * math.pi / 4;
        canvas.drawCircle(c + Offset(math.cos(a), math.sin(a)) * r * 0.85, r * 0.16, paint);
      }
    case 'leaf':
      final p = Path()
        ..moveTo(c.dx - r * 0.8, c.dy + r * 0.8)
        ..quadraticBezierTo(c.dx - r * 0.9, c.dy - r * 0.9, c.dx + r * 0.85, c.dy - r * 0.85)
        ..quadraticBezierTo(c.dx + r * 0.9, c.dy + r * 0.9, c.dx - r * 0.8, c.dy + r * 0.8)
        ..close();
      canvas.drawPath(p, paint);
    case 'star':
      final p = Path();
      for (var i = 0; i < 10; i++) {
        final rr = i.isEven ? r : r * 0.45;
        final a = -math.pi / 2 + i * math.pi / 5;
        final pt = c + Offset(math.cos(a), math.sin(a)) * rr;
        i == 0 ? p.moveTo(pt.dx, pt.dy) : p.lineTo(pt.dx, pt.dy);
      }
      canvas.drawPath(p..close(), paint);
    case 'moon':
      final p = Path.combine(
        PathOperation.difference,
        Path()..addOval(Rect.fromCircle(center: c, radius: r * 0.85)),
        Path()..addOval(Rect.fromCircle(center: c + Offset(r * 0.45, -r * 0.3), radius: r * 0.7)),
      );
      canvas.drawPath(p, paint);
    default:
      canvas.drawCircle(c, r * 0.7, paint);
  }
}
