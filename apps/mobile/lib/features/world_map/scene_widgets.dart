import 'package:material_ui/material_ui.dart';

import '../../core/art/village_painters.dart';

/// Fondo de escena reutilizable (cielo, sol, nubes, colinas) con papel picado opcional.
class SceneBackground extends StatefulWidget {
  const SceneBackground({super.key, this.reduceMotion = false, this.papelPicado = true, this.child});
  final bool reduceMotion, papelPicado;
  final Widget? child;
  @override
  State<SceneBackground> createState() => _SceneBackgroundState();
}

class _SceneBackgroundState extends State<SceneBackground> with SingleTickerProviderStateMixin {
  late final _c = AnimationController(vsync: this, duration: const Duration(seconds: 6));
  @override
  void initState() {
    super.initState();
    if (!widget.reduceMotion) _c.repeat();
  }

  @override
  void dispose() {
    _c.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => Stack(fit: StackFit.expand, children: [
        CustomPaint(painter: _SkyPainter(_c)),
        if (widget.papelPicado)
          Positioned(
            top: 0,
            left: 0,
            right: 0,
            height: 70,
            child: AnimatedBuilder(animation: _c, builder: (_, _) => CustomPaint(painter: PapelPicadoPainter(t: _c.value, flags: 11))),
          ),
        ?widget.child,
      ]);
}

class _SkyPainter extends CustomPainter {
  _SkyPainter(this.anim) : super(repaint: anim);
  final Animation<double> anim;
  @override
  void paint(Canvas canvas, Size size) => paintSkyAndHills(canvas, size, anim.value);
  @override
  bool shouldRepaint(_SkyPainter old) => false;
}
