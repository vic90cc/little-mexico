import 'package:material_ui/material_ui.dart';

import '../common/engine_contract.dart';
import '../common/engine_view.dart';
import 'classification_engine.dart';

/// Vista del Classification Engine: arrastrar o tocar objeto → tocar zona.
class ClassificationView extends StatefulWidget {
  const ClassificationView({super.key, required this.params});
  final EngineViewParams params;
  @override
  State<ClassificationView> createState() => _ClassificationViewState();
}

class _ClassificationViewState extends State<ClassificationView> {
  late final ClassificationEngine engine =
      ClassificationEngine(config: widget.params.config, difficulty: widget.params.difficulty, seed: widget.params.seed);
  String? selected; // modo toque
  String? hintZone;
  String? hoverZone;

  void _attempt(String itemId, String zoneId) {
    final fb = engine.place(itemId, zoneId);
    setState(() {
      selected = null;
      hoverZone = null;
      hintZone = fb.kind == FeedbackKind.hint ? fb.targetId : (fb.isPositive ? null : hintZone);
      if (fb.kind == FeedbackKind.hint) selected = itemId;
    });
    widget.params.onFeedback(fb);
    if (fb.kind == FeedbackKind.activityComplete) widget.params.onComplete(engine.log);
  }

  @override
  Widget build(BuildContext context) {
    final p = widget.params;
    return LayoutBuilder(builder: (context, box) {
      final zoneW = (box.maxWidth / engine.zones.length).clamp(120.0, 260.0);
      final itemSize = (box.maxHeight * 0.22).clamp(72.0, 120.0);
      return Column(
        children: [
          // Bandeja de objetos
          Expanded(
            flex: 4,
            child: Center(
              child: Wrap(
                alignment: WrapAlignment.center,
                spacing: 18,
                runSpacing: 10,
                children: [
                  for (final it in engine.remaining)
                    _Item(
                      key: ValueKey(it.id),
                      item: it,
                      size: itemSize,
                      selected: selected == it.id,
                      dragEnabled: p.dragEnabled,
                      visual: p.visual,
                      onTap: () => setState(() => selected = selected == it.id ? null : it.id),
                    ),
                ],
              ),
            ),
          ),
          // Zonas destino
          Expanded(
            flex: 6,
            child: Row(
              mainAxisAlignment: MainAxisAlignment.spaceEvenly,
              crossAxisAlignment: CrossAxisAlignment.end,
              children: [
                for (final z in engine.zones)
                  DragTarget<String>(
                    onWillAcceptWithDetails: (_) {
                      setState(() => hoverZone = z.id);
                      return true;
                    },
                    onLeave: (_) => setState(() => hoverZone = null),
                    onAcceptWithDetails: (d) => _attempt(d.data, z.id),
                    builder: (context, _, _) => GestureDetector(
                      key: ValueKey('zone_${z.id}'),
                      behavior: HitTestBehavior.opaque,
                      onTap: selected == null ? null : () => _attempt(selected!, z.id),
                      child: GentlePulse(
                        active: hintZone == z.id,
                        reduceMotion: p.reduceMotion,
                        child: SizedBox(
                          width: zoneW,
                          child: Column(
                            mainAxisSize: MainAxisSize.min,
                            children: [
                              // Globos ya entregados flotan sobre la casa (recompensa visual).
                              SizedBox(
                                height: itemSize * 0.5,
                                child: Row(mainAxisAlignment: MainAxisAlignment.center, children: [
                                  for (final it in engine.items.where((i) => i.placedIn == z.id))
                                    p.visual(it.visual, width: itemSize * 0.42, height: itemSize * 0.5),
                                ]),
                              ),
                              p.visual(z.visual, width: zoneW, height: zoneW, highlight: (hoverZone == z.id || hintZone == z.id) ? 1 : 0),
                            ],
                          ),
                        ),
                      ),
                    ),
                  ),
              ],
            ),
          ),
        ],
      );
    });
  }
}

class _Item extends StatelessWidget {
  const _Item({super.key, required this.item, required this.size, required this.selected, required this.dragEnabled, required this.visual, required this.onTap});
  final ClassItem item;
  final double size;
  final bool selected, dragEnabled;
  final VisualBuilder visual;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    final art = AnimatedContainer(
      duration: const Duration(milliseconds: 180),
      padding: const EdgeInsets.all(6),
      decoration: BoxDecoration(
        shape: BoxShape.circle,
        color: selected ? Colors.white.withValues(alpha: 0.85) : Colors.transparent,
        boxShadow: selected ? const [BoxShadow(color: Color(0x5519B5B0), blurRadius: 16, spreadRadius: 4)] : null,
      ),
      child: visual(item.visual, width: size, height: size),
    );
    final tappable = GestureDetector(key: ValueKey('item_${item.id}'), onTap: onTap, child: art);
    if (!dragEnabled) return tappable;
    return Draggable<String>(
      data: item.id,
      feedback: visual(item.visual, width: size * 1.15, height: size * 1.15),
      childWhenDragging: Opacity(opacity: 0.25, child: art),
      child: tappable,
    );
  }
}
