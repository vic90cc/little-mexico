import 'dart:math' as math;
import 'dart:ui';

import 'package:flame/components.dart';
import 'package:flame/game.dart';

import '../../core/design_system/mm_colors.dart';

/// Capa ambiental con Flame: pétalos de cempasúchil y mariposas que flotan suavemente.
/// Decorativa (no interactiva), poca densidad para no distraer. Se desactiva con
/// "reducir movimiento" y en pruebas automatizadas.
class AmbientGame extends FlameGame {
  AmbientGame({this.count = 10, int seed = 3}) : _rnd = math.Random(seed);
  final int count;
  final math.Random _rnd;

  @override
  Color backgroundColor() => const Color(0x00000000);

  @override
  Future<void> onLoad() async {
    for (var i = 0; i < count; i++) {
      add(_Floater(
        isButterfly: i % 4 == 0,
        color: [MMColors.cempasuchil, MMColors.rosa, MMColors.morado, MMColors.terracota][i % 4],
        rnd: _rnd,
      ));
    }
  }
}

class _Floater extends PositionComponent with HasGameReference<AmbientGame> {
  _Floater({required this.isButterfly, required this.color, required this.rnd}) : super(size: Vector2.all(isButterfly ? 22 : 12));
  final bool isButterfly;
  final Color color;
  final math.Random rnd;
  double _phase = 0, _speed = 0, _drift = 0;

  @override
  void onMount() {
    super.onMount();
    _reset(initial: true);
  }

  void _reset({bool initial = false}) {
    final s = game.size;
    position = Vector2(rnd.nextDouble() * s.x, initial ? rnd.nextDouble() * s.y : -20);
    _phase = rnd.nextDouble() * math.pi * 2;
    _speed = 12 + rnd.nextDouble() * 18;
    _drift = (rnd.nextDouble() - 0.5) * 20;
  }

  @override
  void update(double dt) {
    _phase += dt * (isButterfly ? 6 : 1.2);
    position.y += _speed * dt * (isButterfly ? 0.4 : 1);
    position.x += (_drift + math.sin(_phase) * 14) * dt;
    angle = math.sin(_phase) * 0.6;
    if (position.y > game.size.y + 20) _reset();
  }

  @override
  void render(Canvas canvas) {
    final p = Paint()..color = color.withValues(alpha: 0.8);
    if (isButterfly) {
      final flap = (math.sin(_phase) * 0.5 + 0.5) * 0.7 + 0.3;
      canvas.drawOval(Rect.fromCenter(center: Offset(-5 * flap, 0), width: 12 * flap, height: 14), p);
      canvas.drawOval(Rect.fromCenter(center: Offset(5 * flap, 0), width: 12 * flap, height: 14), p);
      canvas.drawLine(const Offset(0, -6), const Offset(0, 6), Paint()
        ..color = MMColors.cacao
        ..strokeWidth = 2);
    } else {
      canvas.drawOval(Rect.fromCenter(center: Offset.zero, width: 12, height: 7), p);
    }
  }
}
