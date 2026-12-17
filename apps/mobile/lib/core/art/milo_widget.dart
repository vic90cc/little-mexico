import 'package:flutter/widgets.dart';

import 'milo_painter.dart';

/// Milo animado (respiración, branquias, parpadeo). Respeta "reducir movimiento".
class AnimatedMilo extends StatefulWidget {
  const AnimatedMilo({super.key, this.size = 200, this.pose = MiloPose.happy, this.reduceMotion = false, this.scarf});
  final double size;
  final MiloPose pose;
  final bool reduceMotion;
  final Color? scarf;

  @override
  State<AnimatedMilo> createState() => _AnimatedMiloState();
}

class _AnimatedMiloState extends State<AnimatedMilo> with SingleTickerProviderStateMixin {
  late final AnimationController _c = AnimationController(vsync: this, duration: const Duration(seconds: 4));

  @override
  void initState() {
    super.initState();
    if (!widget.reduceMotion) _c.repeat();
  }

  @override
  void didUpdateWidget(AnimatedMilo old) {
    super.didUpdateWidget(old);
    if (widget.reduceMotion && _c.isAnimating) _c.stop();
    if (!widget.reduceMotion && !_c.isAnimating) _c.repeat();
  }

  @override
  void dispose() {
    _c.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => Semantics(
        label: 'Milo, el ajolote',
        image: true,
        child: AnimatedBuilder(
          animation: _c,
          builder: (_, _) {
            final t = _c.value;
            // Parpadeo breve cada ciclo (entre 0.90 y 0.94).
            final blink = (t > 0.90 && t < 0.94) ? 1.0 : 0.0;
            return CustomPaint(
              size: Size(widget.size, widget.size * 1.1),
              painter: MiloPainter(pose: widget.pose, t: t, blink: blink, scarf: widget.scarf ?? const Color(0xFF19B5B0)),
            );
          },
        ),
      );
}
