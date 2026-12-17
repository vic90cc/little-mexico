import '../../core/persistence/models.dart';

/// Dificultad adaptativa determinista (sin IA generativa, sin perfiles psicológicos).
///
/// Reglas (ver docs/PEDAGOGICAL_FRAMEWORK.md):
///  - Base: nivel elegido por el adulto o el nivel por defecto de la actividad.
///  - Sube 1 nivel si las 2 últimas sesiones completadas tuvieron ≤1 error y 0 pistas.
///  - Baja 1 nivel si la última sesión tuvo ≥4 errores, ≥2 pistas o quedó incompleta.
///  - Nunca baja de 1 ni supera el máximo del motor. El adulto puede fijar el nivel.
class DifficultyPolicy {
  const DifficultyPolicy();

  int next({
    required int defaultLevel,
    required int maxLevel,
    required List<ActivityResult> history,
    int? parentFixedLevel,
  }) {
    if (parentFixedLevel != null) return parentFixedLevel.clamp(1, maxLevel);
    if (history.isEmpty) return defaultLevel.clamp(1, maxLevel);
    final last = history.last;
    var level = last.difficulty;
    final recent = history.length >= 2 ? history.sublist(history.length - 2) : <ActivityResult>[];
    final consistent = recent.length == 2 && recent.every((r) => r.completed && r.errors <= 1 && r.hints == 0 && r.difficulty == level);
    final struggling = !last.completed || last.errors >= 4 || last.hints >= 2;
    if (struggling) {
      level -= 1;
    } else if (consistent) {
      level += 1;
    }
    return level.clamp(1, maxLevel);
  }
}
