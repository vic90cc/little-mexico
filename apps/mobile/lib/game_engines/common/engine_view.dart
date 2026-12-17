import 'package:flutter/widgets.dart';

import 'engine_contract.dart';

/// Construye un widget a partir de una clave visual del contenido.
typedef VisualBuilder = Widget Function(String key, {double? width, double? height, double highlight});

/// Parámetros comunes de todas las vistas de motor.
class EngineViewParams {
  const EngineViewParams({
    required this.config,
    required this.difficulty,
    required this.seed,
    required this.visual,
    required this.onFeedback,
    required this.onComplete,
    this.reduceMotion = false,
    this.dragEnabled = true,
  });
  final Map<String, dynamic> config;
  final int difficulty, seed;
  final VisualBuilder visual;
  final void Function(EngineFeedback feedback) onFeedback;
  final void Function(AttemptLog log) onComplete;
  final bool reduceMotion;

  /// Si es false, sólo se usa la interacción por toques (accesibilidad motriz).
  final bool dragEnabled;
}

/// Efecto de "pulso" para resaltar pistas sin estímulos agresivos.
class GentlePulse extends StatefulWidget {
  const GentlePulse({super.key, required this.active, required this.child, this.reduceMotion = false});
  final bool active, reduceMotion;
  final Widget child;
  @override
  State<GentlePulse> createState() => _GentlePulseState();
}

class _GentlePulseState extends State<GentlePulse> with SingleTickerProviderStateMixin {
  late final _c = AnimationController(vsync: this, duration: const Duration(milliseconds: 900));
  @override
  void didUpdateWidget(GentlePulse old) {
    super.didUpdateWidget(old);
    _sync();
  }

  @override
  void initState() {
    super.initState();
    _sync();
  }

  void _sync() {
    if (widget.active && !widget.reduceMotion) {
      if (!_c.isAnimating) _c.repeat(reverse: true);
    } else {
      _c.stop();
      _c.value = 0;
    }
  }

  @override
  void dispose() {
    _c.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => AnimatedBuilder(
        animation: _c,
        builder: (_, child) => Transform.scale(scale: 1 + (widget.active ? (widget.reduceMotion ? 0.05 : _c.value * 0.08) : 0), child: child),
        child: widget.child,
      );
}
