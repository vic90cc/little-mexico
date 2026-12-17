import '../common/engine_contract.dart';

/// Engine 04 — Counting Engine. Asociación número–cantidad en varias rondas.
class CountingSpec implements EngineSpec {
  const CountingSpec();
  @override
  String get engineId => 'counting';
  @override
  int get maxDifficulty => 3;

  @override
  List<String> validateConfig(Map<String, dynamic> c) {
    final errors = <String>[];
    if (c['object_visual'] is! String) errors.add('object_visual requerido');
    final rounds = c['rounds'];
    if (rounds is! int || rounds < 1 || rounds > 6) errors.add('rounds debe estar entre 1 y 6');
    final levels = (c['levels'] as Map?) ?? const {};
    for (var l = 1; l <= maxDifficulty; l++) {
      final lv = levels['$l'];
      if (lv is! Map || lv['min'] is! int || lv['max'] is! int || lv['options'] is! int) {
        errors.add('nivel $l inválido');
        continue;
      }
      final (mn, mx, op) = (lv['min'] as int, lv['max'] as int, lv['options'] as int);
      if (mn < 1 || mx > 10 || mn > mx) errors.add('nivel $l: rango preescolar 1..10');
      if (op < 2 || op > 4) errors.add('nivel $l: 2 a 4 opciones');
      if (op > mx) errors.add('nivel $l: no hay suficientes números distintos para $op opciones');
    }
    return errors;
  }
}

class CountingRound {
  CountingRound(this.target, this.options);
  final int target;
  final List<int> options;
  final Set<int> tapped = {};
  bool solved = false;
}

class CountingEngine {
  CountingEngine({required Map<String, dynamic> config, required int difficulty, required int seed}) {
    final errors = const CountingSpec().validateConfig(config);
    if (errors.isNotEmpty) throw EngineConfigError(errors.join('; '));
    level = clampLevel(difficulty, const CountingSpec().maxDifficulty);
    objectVisual = config['object_visual'] as String;
    final lv = (config['levels'] as Map)['$level'] as Map;
    final mn = lv['min'] as int, mx = lv['max'] as int, op = lv['options'] as int;
    final targets = seededShuffle([for (var n = mn; n <= mx; n++) n], seed);
    final n = config['rounds'] as int;
    rounds = [
      for (var r = 0; r < n; r++)
        () {
          final target = targets[r % targets.length];
          final distractors = seededShuffle([for (var k = 1; k <= mx; k++) if (k != target) k], seed + r + 1).take(op - 1);
          final options = [target, ...distractors]..sort();
          return CountingRound(target, options);
        }()
    ];
  }

  late final int level;
  late final String objectVisual;
  late final List<CountingRound> rounds;
  int current = 0;
  final log = AttemptLog();

  CountingRound get round => rounds[current];
  bool get isComplete => rounds.every((r) => r.solved);

  /// Tocar un objeto lo cuenta en voz alta (1, 2, 3...). Devuelve el número dicho.
  int tapObject(int index) {
    round.tapped.add(index);
    return round.tapped.length;
  }

  EngineFeedback answer(int value) {
    if (value == round.target) {
      round.solved = true;
      log.correct();
      if (isComplete) return const EngineFeedback(FeedbackKind.activityComplete);
      current++;
      return const EngineFeedback(FeedbackKind.roundComplete);
    }
    log.error();
    return log.shouldAutoHint ? hint() : const EngineFeedback(FeedbackKind.tryAgain);
  }

  EngineFeedback hint() {
    log.hint();
    return EngineFeedback(FeedbackKind.hint, targetId: 'option_${round.target}');
  }
}
