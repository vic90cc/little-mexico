/// Contrato común de los motores de minijuegos (ver docs/GAME_ENGINE_CONTRACTS.md).
///
/// Reglas: los motores son lógica pura (sin Flutter, sin temática), deterministas dado
/// un `seed`, nunca penalizan (no restan recompensas) y siempre ofrecen una pista.
library;

enum FeedbackKind { correct, tryAgain, hint, roundComplete, activityComplete }

class EngineFeedback {
  const EngineFeedback(this.kind, {this.targetId, this.message});
  final FeedbackKind kind;

  /// Destino sugerido para animar una pista (zona, ranura u opción correcta).
  final String? targetId;
  final String? message;

  bool get isPositive => kind != FeedbackKind.tryAgain && kind != FeedbackKind.hint;
}

/// Métricas de una sesión de actividad; alimentan progreso y dificultad adaptativa.
class AttemptLog {
  int attempts = 0;
  int errors = 0;
  int hintsUsed = 0;
  int consecutiveErrors = 0;

  void correct() {
    attempts++;
    consecutiveErrors = 0;
  }

  void error() {
    attempts++;
    errors++;
    consecutiveErrors++;
  }

  void hint() => hintsUsed++;

  /// Tras 2 errores consecutivos el motor muestra automáticamente una pista.
  bool get shouldAutoHint => consecutiveErrors >= 2;

  Map<String, int> toJson() => {'attempts': attempts, 'errors': errors, 'hints': hintsUsed};
}

class EngineConfigError implements Exception {
  EngineConfigError(this.message);
  final String message;
  @override
  String toString() => 'EngineConfigError: $message';
}

/// Contrato que cada motor publica para validar su configuración desde la Content Factory.
abstract interface class EngineSpec {
  String get engineId;
  int get maxDifficulty;

  /// Devuelve la lista de errores (vacía si la configuración es válida).
  List<String> validateConfig(Map<String, dynamic> config);
}

int clampLevel(int level, int max) => level < 1 ? 1 : (level > max ? max : level);

List<T> seededShuffle<T>(List<T> items, int seed) {
  // LCG propio: reproducible entre plataformas y versiones de Dart.
  final list = [...items];
  var state = seed & 0x7fffffff;
  for (var i = list.length - 1; i > 0; i--) {
    state = (1103515245 * state + 12345) & 0x7fffffff;
    final j = state % (i + 1);
    final tmp = list[i];
    list[i] = list[j];
    list[j] = tmp;
  }
  return list;
}
