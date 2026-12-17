import 'package:material_ui/material_ui.dart';

import '../../app/app_scope.dart';
import '../../core/art/milo_painter.dart';
import '../../core/art/milo_widget.dart';
import '../../core/design_system/mm_colors.dart';
import '../../core/design_system/widgets.dart';
import '../world_map/scene_widgets.dart';
import 'profile_screen.dart';

/// Pantalla de bienvenida: Milo saluda y un solo botón grande invita a jugar.
class WelcomeScreen extends StatelessWidget {
  const WelcomeScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final app = AppScope.of(context);
    final rm = app.settings.reduceMotion;
    return Scaffold(
      body: SceneBackground(
        reduceMotion: rm,
        child: SafeArea(
          child: LayoutBuilder(builder: (context, box) {
            final miloSize = (box.maxHeight * 0.55).clamp(140.0, 380.0);
            return Row(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                AnimatedMilo(size: miloSize, pose: MiloPose.wave, reduceMotion: rm),
                const SizedBox(width: 24),
                Flexible(
                  child: Column(
                    mainAxisAlignment: MainAxisAlignment.center,
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      const _Logo(),
                      const SizedBox(height: 12),
                      const SpeechBubble(text: '¡Hola! Soy Milo. ¿Exploramos México?'),
                      const SizedBox(height: 24),
                      BubbleButton(
                        key: const ValueKey('play_button'),
                        semanticLabel: 'Jugar',
                        size: 120,
                        color: MMColors.jade,
                        onPressed: () => Navigator.of(context).push(MaterialPageRoute(builder: (_) => const ProfileScreen())),
                        child: const Icon(Icons.play_arrow_rounded, size: 72, color: Colors.white),
                      ),
                    ],
                  ),
                ),
              ],
            );
          }),
        ),
      ),
    );
  }
}

/// Logotipo provisional tipográfico multicolor.
class _Logo extends StatelessWidget {
  const _Logo();
  static const _colors = [MMColors.rosa, MMColors.cempasuchil, MMColors.turquesa, MMColors.morado, MMColors.jade, MMColors.terracota];

  @override
  Widget build(BuildContext context) {
    const word = 'Mágico México';
    var i = 0;
    return Semantics(
      label: 'Mágico México Kids',
      header: true,
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Text.rich(
          TextSpan(children: [
            for (final ch in word.characters)
              TextSpan(
                text: ch,
                style: TextStyle(
                  color: ch == ' ' ? null : _colors[i++ % _colors.length],
                  shadows: const [Shadow(color: Colors.white, offset: Offset(0, 3)), Shadow(color: MMColors.sombra, blurRadius: 8, offset: Offset(0, 6))],
                ),
              ),
          ]),
          style: const TextStyle(fontFamily: 'Baloo2', fontSize: 54, fontWeight: FontWeight.w800, height: 1),
        ),
        Container(
          margin: const EdgeInsets.only(top: 4),
          padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 2),
          decoration: BoxDecoration(color: MMColors.rosa, borderRadius: BorderRadius.circular(20)),
          child: const Text('KIDS', style: TextStyle(fontFamily: 'Baloo2', fontSize: 22, fontWeight: FontWeight.w800, color: Colors.white, letterSpacing: 4)),
        ),
      ]),
    );
  }
}
