import 'package:material_ui/material_ui.dart';

import 'mm_colors.dart';
import 'mm_theme.dart';

/// Botón infantil redondo "de caramelo": gradiente, borde inferior 3D y rebote al presionar.
class BubbleButton extends StatefulWidget {
  const BubbleButton({
    super.key,
    required this.onPressed,
    required this.child,
    this.color = MMColors.rosa,
    this.size = MMSizes.kidTarget,
    this.semanticLabel,
    this.circle = true,
    this.width,
  });

  final VoidCallback? onPressed;
  final Widget child;
  final Color color;
  final double size;
  final double? width;
  final String? semanticLabel;
  final bool circle;

  @override
  State<BubbleButton> createState() => _BubbleButtonState();
}

class _BubbleButtonState extends State<BubbleButton> {
  bool _down = false;

  @override
  Widget build(BuildContext context) {
    final c = widget.color;
    final radius = widget.circle ? BorderRadius.circular(widget.size) : BorderRadius.circular(MMSizes.radius);
    return Semantics(
      button: true,
      label: widget.semanticLabel,
      child: GestureDetector(
        onTapDown: (_) => setState(() => _down = true),
        onTapCancel: () => setState(() => _down = false),
        onTapUp: (_) => setState(() => _down = false),
        onTap: widget.onPressed,
        child: AnimatedScale(
          scale: _down ? 0.92 : 1.0,
          duration: const Duration(milliseconds: 110),
          child: Container(
            width: widget.width ?? widget.size,
            height: widget.size,
            decoration: BoxDecoration(
              borderRadius: radius,
              color: MMColors.darken(c, 0.25),
              boxShadow: const [BoxShadow(color: MMColors.sombra, blurRadius: 12, offset: Offset(0, 6))],
            ),
            padding: EdgeInsets.only(bottom: _down ? 2 : 6),
            child: Container(
              decoration: BoxDecoration(
                borderRadius: radius,
                gradient: LinearGradient(
                  begin: Alignment.topCenter,
                  end: Alignment.bottomCenter,
                  colors: [MMColors.lighten(c, 0.25), c],
                ),
                border: Border.all(color: Colors.white.withValues(alpha: 0.55), width: 3),
              ),
              alignment: Alignment.center,
              child: widget.child,
            ),
          ),
        ),
      ),
    );
  }
}

/// Panel cálido con esquinas redondeadas, usado en área parental y tarjetas.
class SoftPanel extends StatelessWidget {
  const SoftPanel({super.key, required this.child, this.color = Colors.white, this.padding = const EdgeInsets.all(20)});
  final Widget child;
  final Color color;
  final EdgeInsets padding;

  @override
  Widget build(BuildContext context) => Container(
        padding: padding,
        decoration: BoxDecoration(
          color: color,
          borderRadius: BorderRadius.circular(MMSizes.radius),
          boxShadow: const [BoxShadow(color: MMColors.sombra, blurRadius: 18, offset: Offset(0, 8))],
        ),
        child: child,
      );
}

/// Bocadillo de diálogo de Milo (subtítulo de la narración).
class SpeechBubble extends StatelessWidget {
  const SpeechBubble({super.key, required this.text, this.maxWidth = 420});
  final String text;
  final double maxWidth;

  @override
  Widget build(BuildContext context) => ConstrainedBox(
        constraints: BoxConstraints(maxWidth: maxWidth),
        child: Container(
          padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 14),
          decoration: BoxDecoration(
            color: Colors.white,
            borderRadius: BorderRadius.circular(24),
            border: Border.all(color: MMColors.rosa.withValues(alpha: 0.35), width: 3),
            boxShadow: const [BoxShadow(color: MMColors.sombra, blurRadius: 10, offset: Offset(0, 4))],
          ),
          child: Text(text, style: Theme.of(context).textTheme.titleLarge?.copyWith(fontSize: 22)),
        ),
      );
}
