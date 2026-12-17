import 'package:material_ui/material_ui.dart';

import '../../core/design_system/mm_colors.dart';
import '../../core/design_system/widgets.dart';
import '../common/engine_contract.dart';
import '../common/engine_view.dart';
import 'counting_engine.dart';

/// Vista del Counting Engine: tocar objetos para contarlos y elegir el número.
class CountingView extends StatefulWidget {
  const CountingView({super.key, required this.params, this.onCount});
  final EngineViewParams params;

  /// Se invoca con el número dicho al tocar un objeto (para narración/subtítulo).
  final void Function(int n)? onCount;
  @override
  State<CountingView> createState() => _CountingViewState();
}

class _CountingViewState extends State<CountingView> {
  late final CountingEngine engine = CountingEngine(config: widget.params.config, difficulty: widget.params.difficulty, seed: widget.params.seed);
  final Map<int, int> labels = {}; // índice de objeto → número asignado
  String? hintOption;

  void _answer(int v) {
    final fb = engine.answer(v);
    setState(() {
      hintOption = fb.kind == FeedbackKind.hint ? fb.targetId : null;
      if (fb.kind == FeedbackKind.roundComplete) labels.clear();
    });
    widget.params.onFeedback(fb);
    if (fb.kind == FeedbackKind.activityComplete) widget.params.onComplete(engine.log);
  }

  @override
  Widget build(BuildContext context) {
    final r = engine.round;
    final p = widget.params;
    return LayoutBuilder(builder: (context, box) {
      final objSize = (box.maxHeight * 0.32).clamp(70.0, 150.0);
      return Column(children: [
        // Indicador de ronda (puntos, sin texto)
        Row(mainAxisAlignment: MainAxisAlignment.center, children: [
          for (var i = 0; i < engine.rounds.length; i++)
            Container(
              margin: const EdgeInsets.all(5),
              width: 16,
              height: 16,
              decoration: BoxDecoration(
                shape: BoxShape.circle,
                color: engine.rounds[i].solved ? MMColors.jade : (i == engine.current ? MMColors.cempasuchil : Colors.white),
                border: Border.all(color: MMColors.cacao.withValues(alpha: 0.25), width: 2),
              ),
            ),
        ]),
        Expanded(
          child: Center(
            child: Wrap(
              key: ValueKey('round_${engine.current}'),
              alignment: WrapAlignment.center,
              spacing: 8,
              runSpacing: 8,
              children: [
                for (var i = 0; i < r.target; i++)
                  GestureDetector(
                    key: ValueKey('object_$i'),
                    onTap: () {
                      if (labels.containsKey(i)) return;
                      final n = engine.tapObject(i);
                      setState(() => labels[i] = n);
                      widget.onCount?.call(n);
                    },
                    child: SizedBox(
                      width: objSize * 0.85,
                      height: objSize,
                      child: Stack(clipBehavior: Clip.none, children: [
                        p.visual(engine.objectVisual, width: objSize * 0.85, height: objSize),
                        if (labels.containsKey(i))
                          Positioned(
                            right: 0,
                            top: 0,
                            child: Container(
                              width: 40,
                              height: 40,
                              alignment: Alignment.center,
                              decoration: const BoxDecoration(color: MMColors.turquesa, shape: BoxShape.circle),
                              child: Text('${labels[i]}', style: const TextStyle(fontFamily: 'Baloo2', fontSize: 24, fontWeight: FontWeight.w800, color: Colors.white)),
                            ),
                          ),
                      ]),
                    ),
                  ),
              ],
            ),
          ),
        ),
        Padding(
          padding: const EdgeInsets.only(bottom: 8),
          child: Row(mainAxisAlignment: MainAxisAlignment.center, children: [
            for (final o in r.options)
              Padding(
                padding: const EdgeInsets.symmetric(horizontal: 10),
                child: GentlePulse(
                  active: hintOption == 'option_$o',
                  reduceMotion: p.reduceMotion,
                  child: BubbleButton(
                    key: ValueKey('option_$o'),
                    semanticLabel: 'Número $o',
                    color: MMColors.cempasuchil,
                    size: 104,
                    onPressed: () => _answer(o),
                    child: Column(mainAxisSize: MainAxisSize.min, children: [
                      Text('$o', style: const TextStyle(fontFamily: 'Baloo2', fontSize: 40, height: 1, fontWeight: FontWeight.w800, color: MMColors.cacao)),
                      _Dots(n: o),
                    ]),
                  ),
                ),
              ),
          ]),
        ),
      ]);
    });
  }
}

/// Representación en puntos (como dado) para asociar número y cantidad.
class _Dots extends StatelessWidget {
  const _Dots({required this.n});
  final int n;
  @override
  Widget build(BuildContext context) => SizedBox(
        width: 56,
        child: Wrap(alignment: WrapAlignment.center, spacing: 3, runSpacing: 3, children: [
          for (var i = 0; i < n; i++) Container(width: 8, height: 8, decoration: const BoxDecoration(color: MMColors.cacao, shape: BoxShape.circle)),
        ]),
      );
}
