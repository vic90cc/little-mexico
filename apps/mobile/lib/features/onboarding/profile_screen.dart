import 'package:material_ui/material_ui.dart';

import '../../app/app_scope.dart';
import '../../core/art/milo_painter.dart';
import '../../core/design_system/mm_colors.dart';
import '../../core/design_system/widgets.dart';
import '../world_map/scene_widgets.dart';
import '../world_map/village_map_screen.dart';

/// "¿Quién juega?": cada perfil es un Milo con pañoleta de color (sin necesidad de leer).
class ProfileScreen extends StatelessWidget {
  const ProfileScreen({super.key});

  static const avatarColors = ['turquoise', 'yellow', 'purple', 'green'];

  Future<void> _enter(BuildContext context, Future<void> Function() select) async {
    await select();
    if (!context.mounted) return;
    Navigator.of(context).pushReplacement(MaterialPageRoute(builder: (_) => const VillageMapScreen()));
  }

  @override
  Widget build(BuildContext context) {
    final app = AppScope.of(context);
    final profiles = app.profiles;
    return Scaffold(
      body: SceneBackground(
        reduceMotion: app.settings.reduceMotion,
        child: SafeArea(
          child: Column(children: [
            Align(
              alignment: Alignment.topLeft,
              child: Padding(
                padding: const EdgeInsets.all(12),
                child: BubbleButton(
                  semanticLabel: 'Regresar',
                  size: 72,
                  color: MMColors.turquesa,
                  onPressed: () => Navigator.of(context).pop(),
                  child: const Icon(Icons.arrow_back_rounded, color: Colors.white, size: 40),
                ),
              ),
            ),
            const SpeechBubble(text: '¿Quién va a jugar?'),
            Expanded(
              child: Center(
                child: Wrap(spacing: 28, runSpacing: 20, alignment: WrapAlignment.center, children: [
                  for (final p in profiles)
                    _AvatarButton(
                      key: ValueKey('profile_${p.id}'),
                      colorKey: p.avatar,
                      onTap: () => _enter(context, () => app.selectProfile(p)),
                    ),
                  // Primer uso: crear un perfil local con un toque. Más perfiles: área parental.
                  if (profiles.isEmpty)
                    _AvatarButton(
                      key: const ValueKey('profile_new'),
                      colorKey: avatarColors.first,
                      isNew: true,
                      onTap: () => _enter(context, () async => app.selectProfile(await app.createProfile(avatar: avatarColors.first))),
                    ),
                ]),
              ),
            ),
          ]),
        ),
      ),
    );
  }
}

class _AvatarButton extends StatelessWidget {
  const _AvatarButton({super.key, required this.colorKey, required this.onTap, this.isNew = false});
  final String colorKey;
  final VoidCallback onTap;
  final bool isNew;

  @override
  Widget build(BuildContext context) {
    final c = MMColors.gameColors[colorKey] ?? MMColors.turquesa;
    return Semantics(
      button: true,
      label: isNew ? 'Empezar a jugar' : 'Perfil',
      child: GestureDetector(
        onTap: onTap,
        child: Container(
          width: 170,
          height: 190,
          padding: const EdgeInsets.all(10),
          decoration: BoxDecoration(
            color: Colors.white.withValues(alpha: 0.9),
            borderRadius: BorderRadius.circular(36),
            border: Border.all(color: c, width: 6),
            boxShadow: const [BoxShadow(color: MMColors.sombra, blurRadius: 16, offset: Offset(0, 8))],
          ),
          child: CustomPaint(painter: MiloPainter(pose: isNew ? MiloPose.wave : MiloPose.happy, scarf: c)),
        ),
      ),
    );
  }
}
