import 'package:material_ui/material_ui.dart';

import '../../core/design_system/mm_colors.dart';
import '../common/engine_contract.dart';
import '../common/engine_view.dart';
import 'puzzle_engine.dart';

/// Vista del Puzzle Engine: tablero con silueta + bandeja de piezas.
class PuzzleView extends StatefulWidget {
  const PuzzleView({super.key, required this.params});
  final EngineViewParams params;
  @override
  State<PuzzleView> createState() => _PuzzleViewState();
}

class _PuzzleViewState extends State<PuzzleView> {
  late final PuzzleEngine engine = PuzzleEngine(config: widget.params.config, difficulty: widget.params.difficulty, seed: widget.params.seed);
  final _boardKey = GlobalKey();
  String? selected;
  String? hintSlot;

  void _emit(EngineFeedback fb, String pieceId) {
    setState(() {
      hintSlot = fb.kind == FeedbackKind.hint ? fb.targetId : (fb.isPositive ? null : hintSlot);
      selected = fb.kind == FeedbackKind.hint ? pieceId : null;
    });
    widget.params.onFeedback(fb);
    if (fb.kind == FeedbackKind.activityComplete) widget.params.onComplete(engine.log);
  }

  void _dropGlobal(String pieceId, Offset globalCenter) {
    final box = _boardKey.currentContext!.findRenderObject() as RenderBox;
    final local = box.globalToLocal(globalCenter);
    _emit(engine.dropAt(pieceId, local.dx / box.size.width, local.dy / box.size.height), pieceId);
  }

  Widget _pieceArt(PuzzlePiece p, double boardW, double boardH) {
    final cw = boardW / engine.cols, ch = boardH / engine.rows;
    return SizedBox(
      width: cw,
      height: ch,
      child: ClipRRect(
        borderRadius: BorderRadius.circular(10),
        child: OverflowBox(
          alignment: Alignment.topLeft,
          minWidth: boardW,
          maxWidth: boardW,
          minHeight: boardH,
          maxHeight: boardH,
          child: Transform.translate(
            offset: Offset(-p.col * cw, -p.row * ch),
            child: widget.params.visual(engine.image, width: boardW, height: boardH),
          ),
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final params = widget.params;
    return LayoutBuilder(builder: (context, box) {
      final landscape = box.maxWidth > box.maxHeight;
      final boardSide = landscape ? (box.maxHeight * 0.92).clamp(160.0, 560.0) : (box.maxWidth * 0.86).clamp(160.0, 560.0);
      final cw = boardSide / engine.cols, ch = boardSide / engine.rows;
      final trayScale = engine.pieceCount <= 4 ? 0.8 : 0.62;

      final board = SizedBox(
        key: _boardKey,
        width: boardSide,
        height: boardSide,
        child: Stack(children: [
          // Silueta de referencia
          Positioned.fill(
            child: Opacity(opacity: engine.showSilhouette ? 0.22 : 0, child: params.visual(engine.image, width: boardSide, height: boardSide)),
          ),
          for (final p in engine.tray)
            Positioned(
              left: p.col * cw,
              top: p.row * ch,
              child: GestureDetector(
                key: ValueKey('slot_${p.index}'),
                behavior: HitTestBehavior.opaque,
                onTap: selected == null ? null : () => _emit(engine.dropOnSlot(selected!, p.index), selected!),
                child: GentlePulse(
                  active: hintSlot == 'slot_${p.index}',
                  reduceMotion: params.reduceMotion,
                  child: Container(
                    width: cw,
                    height: ch,
                    decoration: BoxDecoration(
                      borderRadius: BorderRadius.circular(10),
                      border: Border.all(
                        color: hintSlot == 'slot_${p.index}' ? MMColors.turquesa : Colors.white.withValues(alpha: 0.9),
                        width: hintSlot == 'slot_${p.index}' ? 5 : 2,
                      ),
                    ),
                    child: p.placed ? _pieceArt(p, boardSide, boardSide) : null,
                  ),
                ),
              ),
            ),
        ]),
      );

      final tray = Wrap(
        alignment: WrapAlignment.center,
        spacing: 12,
        runSpacing: 12,
        children: [
          for (final p in engine.tray.where((p) => !p.placed))
            Builder(builder: (context) {
              final art = Transform.scale(
                scale: trayScale,
                child: AnimatedContainer(
                  duration: const Duration(milliseconds: 160),
                  decoration: BoxDecoration(
                    borderRadius: BorderRadius.circular(12),
                    boxShadow: [BoxShadow(color: selected == p.id ? const Color(0x8819B5B0) : MMColors.sombra, blurRadius: selected == p.id ? 18 : 8, spreadRadius: selected == p.id ? 4 : 0)],
                  ),
                  child: _pieceArt(p, boardSide, boardSide),
                ),
              );
              final tappable = GestureDetector(
                key: ValueKey('piece_${p.index}'),
                onTap: () => setState(() => selected = selected == p.id ? null : p.id),
                child: SizedBox(width: cw * trayScale, height: ch * trayScale, child: OverflowBox(maxWidth: cw, maxHeight: ch, child: art)),
              );
              if (!params.dragEnabled) return tappable;
              return Draggable<String>(
                data: p.id,
                feedback: Opacity(opacity: 0.9, child: _pieceArt(p, boardSide, boardSide)),
                feedbackOffset: Offset.zero,
                childWhenDragging: Opacity(opacity: 0.2, child: tappable),
                onDragEnd: (d) {
                  if (!d.wasAccepted) _dropGlobal(p.id, d.offset + Offset(cw / 2, ch / 2));
                },
                child: tappable,
              );
            }),
        ],
      );

      return landscape
          ? Row(mainAxisAlignment: MainAxisAlignment.spaceEvenly, children: [board, SizedBox(width: box.maxWidth - boardSide - 48, child: Center(child: SingleChildScrollView(child: tray)))])
          : Column(mainAxisAlignment: MainAxisAlignment.spaceEvenly, children: [board, Flexible(child: SingleChildScrollView(child: tray))]);
    });
  }
}
