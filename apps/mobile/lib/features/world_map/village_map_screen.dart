import 'dart:async';
import 'dart:math' as math;

import 'package:flame/game.dart';
import 'package:material_ui/material_ui.dart';

import '../../app/app_scope.dart';
import '../../content/models/content_models.dart';
import '../../core/art/milo_painter.dart';
import '../../core/art/milo_widget.dart';
import '../../core/art/village_painters.dart';
import '../../core/audio/audio_service.dart';
import '../../core/design_system/mm_colors.dart';
import '../../core/design_system/widgets.dart';
import '../activity/activity_screen.dart';
import '../activity/rest_guard.dart';
import '../parent_area/parent_gate_screen.dart';
import '../passport/passport_screen.dart';
import 'ambient_layer.dart';

/// Mapa interactivo del parque: panorama desplazable horizontalmente.
/// No hay candados ni precios: los mundos no disponibles son decoración.
class VillageMapScreen extends StatefulWidget {
  const VillageMapScreen({super.key});
  @override
  State<VillageMapScreen> createState() => _VillageMapScreenState();
}

class _VillageMapScreenState extends State<VillageMapScreen> with SingleTickerProviderStateMixin {
  late final _anim = AnimationController(vsync: this, duration: const Duration(seconds: 5));
  AmbientGame? _ambient;
  String? _caption;
  Timer? _captionTimer;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    final app = AppScope.read(context);
    if (!app.settings.reduceMotion && !_anim.isAnimating) _anim.repeat();
    _ambient ??= app.ambientEffects && !app.settings.reduceMotion ? AmbientGame() : null;
    WidgetsBinding.instance.addPostFrameCallback((_) => app.setChildAreaVisible(true));
  }

  @override
  void dispose() {
    _anim.dispose();
    _captionTimer?.cancel();
    super.dispose();
  }

  void _say(String text) {
    setState(() => _caption = text);
    _captionTimer?.cancel();
    _captionTimer = Timer(const Duration(seconds: 4), () {
      if (mounted) setState(() => _caption = null);
    });
  }

  Future<void> _openActivity(ActivityConfig a) async {
    final app = AppScope.read(context);
    unawaited(app.audio.play(Sfx.tap));
    await Navigator.of(context).push(MaterialPageRoute(builder: (_) => ActivityScreen(activity: a)));
    if (mounted) setState(() {});
  }

  @override
  Widget build(BuildContext context) {
    final app = AppScope.of(context);
    final catalog = app.catalog;
    final village = catalog.activities;
    final kitchenOpen = app.canAccessWorld('mexican_kitchen');
    return Scaffold(
      body: RestGuard(
        child: LayoutBuilder(builder: (context, box) {
          final h = box.maxHeight;
          final w = math.max(box.maxWidth, h * 2.4);
          Offset at(double x, double y) => Offset(w * x, h * y);
          final houseSize = h * 0.30;

          Widget hotspot({required String key, required double x, required double y, required Widget art, required VoidCallback onTap, String? stampId, String? badgeVisual}) {
            final earned = stampId != null && app.earnedStamps.contains(stampId);
            return Positioned(
              left: at(x, y).dx,
              top: at(x, y).dy,
              child: GestureDetector(
                key: ValueKey(key),
                behavior: HitTestBehavior.opaque,
                onTap: onTap,
                child: Stack(clipBehavior: Clip.none, children: [
                  art,
                  if (badgeVisual != null)
                    Positioned(
                      top: -h * 0.06,
                      left: 0,
                      right: 0,
                      child: AnimatedBuilder(
                        animation: _anim,
                        builder: (_, child) => Transform.translate(offset: Offset(0, math.sin(_anim.value * 2 * math.pi) * 4), child: child),
                        child: Center(
                          child: Container(
                            width: h * 0.11,
                            height: h * 0.11,
                            padding: const EdgeInsets.all(6),
                            decoration: BoxDecoration(
                              color: Colors.white,
                              shape: BoxShape.circle,
                              border: Border.all(color: earned ? MMColors.cempasuchil : Colors.white, width: 4),
                              boxShadow: const [BoxShadow(color: MMColors.sombra, blurRadius: 8, offset: Offset(0, 4))],
                            ),
                            child: Stack(clipBehavior: Clip.none, children: [
                              Positioned.fill(child: app.catalog.activities.isEmpty ? const SizedBox() : _badgeArt(badgeVisual)),
                              if (earned) const Positioned(right: -14, top: -14, child: Icon(Icons.star_rounded, color: MMColors.cempasuchil, size: 30)),
                            ]),
                          ),
                        ),
                      ),
                    ),
                ]),
              ),
            );
          }

          return Stack(children: [
            SingleChildScrollView(
              key: const ValueKey('map_scroll'),
              scrollDirection: Axis.horizontal,
              child: SizedBox(
                width: w,
                height: h,
                child: Stack(clipBehavior: Clip.none, children: [
                  Positioned.fill(child: CustomPaint(painter: _GroundPainter(_anim))),
                  Positioned(top: 0, left: 0, width: w, height: 80, child: AnimatedBuilder(animation: _anim, builder: (_, _) => CustomPaint(painter: PapelPicadoPainter(t: _anim.value, flags: 24)))),
                  // Decoración: kiosco, fuente y árboles
                  Positioned.fill(child: CustomPaint(painter: _PlazaPainter(_anim))),
                  // Atracción 1: Las casas de colores
                  if (village['color_houses'] != null)
                    hotspot(
                      key: 'spot_color_houses',
                      x: 0.03,
                      y: 0.50,
                      stampId: 'stamp_color_houses',
                      badgeVisual: 'balloon',
                      onTap: () => _openActivity(village['color_houses']!),
                      art: SizedBox(
                        width: houseSize * 2.4,
                        height: houseSize * 1.1,
                        child: Stack(children: [
                          Positioned(left: 0, bottom: 0, child: CustomPaint(size: Size.square(houseSize), painter: HousePainter(color: MMColors.rosa, symbol: 'heart'))),
                          Positioned(left: houseSize * 0.7, bottom: houseSize * 0.08, child: CustomPaint(size: Size.square(houseSize), painter: HousePainter(color: MMColors.cempasuchil, symbol: 'sun'))),
                          Positioned(left: houseSize * 1.4, bottom: 0, child: CustomPaint(size: Size.square(houseSize), painter: HousePainter(color: MMColors.turquesa, symbol: 'drop'))),
                        ]),
                      ),
                    ),
                  // Atracción 2: Construye tu casita
                  if (village['build_house'] != null)
                    hotspot(
                      key: 'spot_build_house',
                      x: 0.60,
                      y: 0.50,
                      stampId: 'stamp_build_house',
                      badgeVisual: 'puzzle',
                      onTap: () => _openActivity(village['build_house']!),
                      art: SizedBox(width: houseSize * 1.2, height: houseSize * 1.2, child: CustomPaint(painter: _BuildSitePainter())),
                    ),
                  // Atracción 3: Cuenta las macetas
                  if (village['count_pots'] != null)
                    hotspot(
                      key: 'spot_count_pots',
                      x: 0.47,
                      y: 0.70,
                      stampId: 'stamp_count_pots',
                      badgeVisual: 'pot',
                      onTap: () => _openActivity(village['count_pots']!),
                      art: SizedBox(
                        width: h * 0.42,
                        height: h * 0.24,
                        child: CustomPaint(painter: _PotStandPainter()),
                      ),
                    ),
                  // Cocinita mexicana (premium). Sin candado ni mensaje comercial al niño.
                  hotspot(
                    key: 'spot_kitchen',
                    x: 0.76,
                    y: 0.46,
                    onTap: () => _say(kitchenOpen && catalog.activitiesOf('mexican_kitchen').isNotEmpty
                        ? '¡Vamos a la cocinita!'
                        : '¡Aquí están preparando una cocinita deliciosa!'),
                    art: SizedBox(width: h * 0.5, height: h * 0.42, child: CustomPaint(painter: _KitchenStallPainter(open: kitchenOpen))),
                  ),
                  // Milo en la plaza
                  Positioned(
                    left: at(0.30, 0.62).dx,
                    top: at(0.30, 0.62).dy,
                    child: GestureDetector(
                      key: const ValueKey('map_milo'),
                      onTap: () => _say('¡Toca una casita para jugar!'),
                      child: AnimatedMilo(size: h * 0.32, pose: MiloPose.happy, reduceMotion: app.settings.reduceMotion, scarf: MMColors.gameColors[app.active?.avatar]),
                    ),
                  ),
                  if (_ambient != null) Positioned.fill(child: IgnorePointer(child: GameWidget(game: _ambient!))),
                ]),
              ),
            ),
            // Controles fijos
            SafeArea(
              child: Padding(
                padding: const EdgeInsets.all(12),
                child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
                  BubbleButton(
                    key: const ValueKey('passport_button'),
                    semanticLabel: 'Pasaporte mágico',
                    size: 84,
                    color: MMColors.morado,
                    onPressed: () => Navigator.of(context).push(MaterialPageRoute(builder: (_) => const PassportScreen())),
                    child: const Icon(Icons.menu_book_rounded, color: Colors.white, size: 44),
                  ),
                  const Spacer(),
                  if (_caption != null) SpeechBubble(text: _caption!),
                  const Spacer(),
                  // Acceso adulto: discreto y protegido por la puerta parental.
                  Opacity(
                    opacity: 0.55,
                    child: IconButton(
                      key: const ValueKey('parent_button'),
                      tooltip: 'Área para adultos',
                      iconSize: 30,
                      onPressed: () => Navigator.of(context).push(MaterialPageRoute(builder: (_) => const ParentGateScreen())),
                      icon: const Icon(Icons.settings_rounded, color: MMColors.cacao),
                    ),
                  ),
                ]),
              ),
            ),
          ]);
        }),
      ),
    );
  }

  Widget _badgeArt(String kind) => CustomPaint(
        painter: switch (kind) {
          'balloon' => BalloonPainter(color: MMColors.rosa, symbol: 'heart'),
          'pot' => PotPainter(),
          _ => _PuzzleIconPainter(),
        },
      );
}

class _GroundPainter extends CustomPainter {
  _GroundPainter(this.anim) : super(repaint: anim);
  final Animation<double> anim;
  @override
  void paint(Canvas canvas, Size size) {
    paintSkyAndHills(canvas, size, anim.value);
    // Plaza empedrada
    final plaza = Rect.fromCenter(center: Offset(size.width * 0.40, size.height * 0.86), width: size.width * 0.42, height: size.height * 0.36);
    canvas.drawOval(plaza, Paint()..color = MMColors.piedra);
    canvas.drawOval(plaza.deflate(18), Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = 6
      ..color = MMColors.terracota.withValues(alpha: 0.35));
    // Caminos
    final path = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = size.height * 0.07
      ..strokeCap = StrokeCap.round
      ..color = MMColors.piedra;
    canvas.drawPath(
        Path()
          ..moveTo(size.width * 0.12, size.height * 0.95)
          ..quadraticBezierTo(size.width * 0.20, size.height * 0.8, size.width * 0.24, size.height * 0.84),
        path);
    canvas.drawPath(
        Path()
          ..moveTo(size.width * 0.58, size.height * 0.86)
          ..quadraticBezierTo(size.width * 0.72, size.height * 0.98, size.width * 0.86, size.height * 0.86),
        path);
    // Canal con trajinera (mundo futuro: decoración, sin mensajes comerciales)
    final canal = Rect.fromLTWH(size.width * 0.9, size.height * 0.7, size.width * 0.1, size.height * 0.3);
    canvas.drawRect(canal, Paint()..color = MMColors.cenote);
    for (var i = 0; i < 4; i++) {
      canvas.drawLine(Offset(canal.left + 20, canal.top + 30 + i * 22.0), Offset(canal.left + 70, canal.top + 30 + i * 22.0),
          Paint()
            ..strokeWidth = 3
            ..color = Colors.white.withValues(alpha: 0.35));
    }
    final boat = Offset(size.width * 0.95 + math.sin(anim.value * 2 * math.pi) * 6, size.height * 0.84);
    canvas.drawRRect(RRect.fromRectAndRadius(Rect.fromCenter(center: boat, width: size.width * 0.07, height: 22), const Radius.circular(10)), Paint()..color = MMColors.cempasuchil);
    canvas.drawRect(Rect.fromCenter(center: boat.translate(0, -26), width: size.width * 0.06, height: 8), Paint()..color = MMColors.rosa);
    for (final dx in [-0.025, 0.025]) {
      canvas.drawLine(boat.translate(size.width * dx, -8), boat.translate(size.width * dx, -26), Paint()
        ..strokeWidth = 4
        ..color = MMColors.jadeDeep);
    }
  }

  @override
  bool shouldRepaint(_GroundPainter old) => false;
}

class _PlazaPainter extends CustomPainter {
  _PlazaPainter(this.anim) : super(repaint: anim);
  final Animation<double> anim;
  @override
  void paint(Canvas canvas, Size size) {
    final s = size.height / 700;
    for (final (x, y, sc) in [(0.02, 0.66, 1.1), (0.28, 0.6, 0.9), (0.56, 0.62, 1.0), (0.73, 0.64, 0.9), (0.88, 0.66, 1.2), (0.98, 0.68, 0.8)]) {
      paintTree(canvas, Offset(size.width * x, size.height * y), s * sc * 1.4);
    }
    paintKiosk(canvas, Offset(size.width * 0.40, size.height * 0.76), s * 1.15);
    paintFountain(canvas, Offset(size.width * 0.23, size.height * 0.98), s * 1.1, anim.value);
  }

  @override
  bool shouldRepaint(_PlazaPainter old) => false;
}

class _BuildSitePainter extends CustomPainter {
  @override
  void paint(Canvas canvas, Size size) {
    final house = Size.square(size.width * 0.85);
    canvas.save();
    canvas.translate(size.width * 0.075, size.height - house.height);
    HousePainter(color: MMColors.morado, symbol: 'moon').paint(canvas, house);
    canvas.restore();
    // Andamio de madera
    final wood = Paint()
      ..strokeWidth = size.width * 0.03
      ..strokeCap = StrokeCap.round
      ..color = const Color(0xFFB07A4F);
    for (final x in [0.04, 0.96]) {
      canvas.drawLine(Offset(size.width * x, size.height * 0.3), Offset(size.width * x, size.height), wood);
    }
    canvas.drawLine(Offset(size.width * 0.02, size.height * 0.45), Offset(size.width * 0.98, size.height * 0.45), wood);
    // Pieza de rompecabezas flotante (indica "armar")
    _PuzzleIconPainter().paint(canvas..save()..translate(size.width * 0.62, size.height * 0.02), Size.square(size.width * 0.3));
    canvas.restore();
  }

  @override
  bool shouldRepaint(covariant CustomPainter oldDelegate) => false;
}

class _PuzzleIconPainter extends CustomPainter {
  @override
  void paint(Canvas canvas, Size size) {
    final u = size.width / 10;
    final p = Path()
      ..moveTo(u, u * 2)
      ..lineTo(u * 4, u * 2)
      ..arcToPoint(Offset(u * 6, u * 2), radius: Radius.circular(u * 1.1), clockwise: true)
      ..lineTo(u * 9, u * 2)
      ..lineTo(u * 9, u * 5)
      ..arcToPoint(Offset(u * 9, u * 7), radius: Radius.circular(u * 1.1), clockwise: true)
      ..lineTo(u * 9, u * 9)
      ..lineTo(u, u * 9)
      ..close();
    canvas.drawPath(p, Paint()..color = MMColors.turquesa);
    canvas.drawPath(p, Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = u * 0.5
      ..color = Colors.white);
  }

  @override
  bool shouldRepaint(covariant CustomPainter oldDelegate) => false;
}

class _PotStandPainter extends CustomPainter {
  @override
  void paint(Canvas canvas, Size size) {
    canvas.drawRRect(RRect.fromRectAndRadius(Rect.fromLTWH(0, size.height * 0.78, size.width, size.height * 0.16), const Radius.circular(8)), Paint()..color = const Color(0xFFB07A4F));
    for (var i = 0; i < 4; i++) {
      canvas.save();
      canvas.translate(size.width * (0.02 + i * 0.24), 0);
      PotPainter(flowerColor: i.isEven ? MMColors.cempasuchil : MMColors.terracota).paint(canvas, Size(size.width * 0.24, size.height * 0.84));
      canvas.restore();
    }
  }

  @override
  bool shouldRepaint(covariant CustomPainter oldDelegate) => false;
}

class _KitchenStallPainter extends CustomPainter {
  _KitchenStallPainter({required this.open});
  final bool open;
  @override
  void paint(Canvas canvas, Size size) {
    final w = size.width, h = size.height;
    canvas.drawOval(Rect.fromCenter(center: Offset(w / 2, h * 0.98), width: w, height: h * 0.06), Paint()..color = MMColors.sombra);
    // Mostrador
    canvas.drawRRect(RRect.fromRectAndRadius(Rect.fromLTWH(w * 0.08, h * 0.55, w * 0.84, h * 0.42), const Radius.circular(12)), Paint()..color = const Color(0xFFC98B5A));
    canvas.drawRect(Rect.fromLTWH(w * 0.08, h * 0.55, w * 0.84, h * 0.06), Paint()..color = const Color(0xFF9C6A43));
    // Postes
    for (final x in [0.1, 0.9]) {
      canvas.drawRect(Rect.fromLTWH(w * x - 5, h * 0.18, 10, h * 0.4), Paint()..color = const Color(0xFF9C6A43));
    }
    // Toldo rayado
    final stripes = 7;
    for (var i = 0; i < stripes; i++) {
      final r = Rect.fromLTWH(w * 0.02 + i * w * 0.96 / stripes, h * 0.08, w * 0.96 / stripes, h * 0.16);
      canvas.drawRect(r, Paint()..color = i.isEven ? MMColors.rosa : Colors.white);
      canvas.drawArc(Rect.fromLTWH(r.left, r.bottom - r.width / 2, r.width, r.width), 0, math.pi, true, Paint()..color = i.isEven ? MMColors.rosa : Colors.white);
    }
    // Comal, ollas y canasta de aguacates (decoración)
    canvas.drawOval(Rect.fromCenter(center: Offset(w * 0.3, h * 0.55), width: w * 0.24, height: h * 0.06), Paint()..color = const Color(0xFF4A4A4A));
    canvas.drawCircle(Offset(w * 0.3, h * 0.52), w * 0.06, Paint()..color = const Color(0xFFF3E3B5));
    canvas.drawRRect(RRect.fromRectAndRadius(Rect.fromLTWH(w * 0.55, h * 0.4, w * 0.16, h * 0.15), const Radius.circular(10)), Paint()..color = MMColors.terracota);
    for (var i = 0; i < 3; i++) {
      canvas.drawOval(Rect.fromCenter(center: Offset(w * (0.76 + i * 0.05), h * 0.51), width: w * 0.05, height: h * 0.07), Paint()..color = MMColors.jadeDeep);
    }
    if (!open) {
      // "En preparación": cortina de papel picado a media altura (no candado).
      PapelPicadoPainter(flags: 5).paint(canvas..save()..translate(w * 0.1, h * 0.24), Size(w * 0.8, h * 0.16));
      canvas.restore();
    }
  }

  @override
  bool shouldRepaint(_KitchenStallPainter old) => old.open != open;
}
