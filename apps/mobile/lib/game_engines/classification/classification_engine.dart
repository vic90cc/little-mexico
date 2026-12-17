import '../common/engine_contract.dart';

/// Engine 01 — Classification Engine.
/// Clasifica objetos en zonas según un atributo (color, tamaño, categoría).
class ClassificationSpec implements EngineSpec {
  const ClassificationSpec();
  @override
  String get engineId => 'classification';
  @override
  int get maxDifficulty => 3;

  @override
  List<String> validateConfig(Map<String, dynamic> c) {
    final errors = <String>[];
    final attribute = c['sort_by'];
    if (attribute is! String) errors.add('sort_by requerido');
    final zones = (c['zones'] as List?) ?? const [];
    final pool = (c['item_pool'] as List?) ?? const [];
    final levels = (c['levels'] as Map?) ?? const {};
    if (zones.length < 2) errors.add('se requieren al menos 2 zonas');
    if (pool.isEmpty) errors.add('item_pool vacío');
    final zoneValues = <String>{};
    final zoneIds = <String>{};
    for (final z in zones) {
      if (z is! Map || z['id'] is! String || z['accepts'] is! String || z['visual'] is! String) {
        errors.add('zona inválida: $z');
        continue;
      }
      if (!zoneIds.add(z['id'] as String)) errors.add('zona duplicada: ${z['id']}');
      zoneValues.add(z['accepts'] as String);
    }
    for (final it in pool) {
      if (it is! Map || it['id'] is! String || it['visual'] is! String || it[attribute] is! String) {
        errors.add('objeto inválido: $it');
        continue;
      }
      // Respuesta válida garantizada: cada objeto debe tener una zona que lo acepte.
      if (!zoneValues.contains(it[attribute])) errors.add('objeto ${it['id']} sin zona que lo acepte');
    }
    for (var l = 1; l <= maxDifficulty; l++) {
      final lv = levels['$l'];
      if (lv is! Map || lv['zones'] is! int || lv['items_per_zone'] is! int) {
        errors.add('nivel $l inválido');
        continue;
      }
      if ((lv['zones'] as int) > zones.length || (lv['zones'] as int) < 2) errors.add('nivel $l: zonas fuera de rango');
      if ((lv['items_per_zone'] as int) < 1) errors.add('nivel $l: items_per_zone < 1');
    }
    return errors;
  }
}

class ClassItem {
  ClassItem({required this.id, required this.visual, required this.value});
  final String id;
  final String visual;
  final String value;
  String? placedIn;
}

class ClassZone {
  const ClassZone({required this.id, required this.visual, required this.accepts});
  final String id;
  final String visual;
  final String accepts;
}

class ClassificationEngine {
  ClassificationEngine({required Map<String, dynamic> config, required int difficulty, required int seed}) {
    final errors = const ClassificationSpec().validateConfig(config);
    if (errors.isNotEmpty) throw EngineConfigError(errors.join('; '));
    level = clampLevel(difficulty, const ClassificationSpec().maxDifficulty);
    final lv = (config['levels'] as Map)['$level'] as Map;
    final attribute = config['sort_by'] as String;
    final allZones = [
      for (final z in config['zones'] as List)
        ClassZone(id: z['id'] as String, visual: z['visual'] as String, accepts: z['accepts'] as String)
    ];
    zones = seededShuffle(allZones, seed).take(lv['zones'] as int).toList();
    final perZone = lv['items_per_zone'] as int;
    final pool = (config['item_pool'] as List).cast<Map>();
    final chosen = <ClassItem>[];
    var n = 0;
    for (final z in zones) {
      final matching = pool.where((it) => it[attribute] == z.accepts).toList();
      for (var k = 0; k < perZone; k++) {
        final src = matching[k % matching.length];
        chosen.add(ClassItem(id: '${src['id']}_${n++}', visual: src['visual'] as String, value: z.accepts));
      }
    }
    items = seededShuffle(chosen, seed + 7);
  }

  late final int level;
  late final List<ClassZone> zones;
  late final List<ClassItem> items;
  final log = AttemptLog();

  List<ClassItem> get remaining => items.where((i) => i.placedIn == null).toList();
  bool get isComplete => remaining.isEmpty;

  ClassZone correctZoneFor(String itemId) {
    final item = items.firstWhere((i) => i.id == itemId);
    return zones.firstWhere((z) => z.accepts == item.value);
  }

  /// Coloca un objeto (por arrastre o por toque objeto→zona).
  EngineFeedback place(String itemId, String zoneId) {
    final item = items.firstWhere((i) => i.id == itemId);
    if (item.placedIn != null) return const EngineFeedback(FeedbackKind.correct);
    final zone = zones.firstWhere((z) => z.id == zoneId);
    if (zone.accepts == item.value) {
      item.placedIn = zone.id;
      log.correct();
      if (isComplete) return const EngineFeedback(FeedbackKind.activityComplete);
      return EngineFeedback(FeedbackKind.correct, targetId: zone.id);
    }
    log.error();
    if (log.shouldAutoHint) return hint(itemId);
    return const EngineFeedback(FeedbackKind.tryAgain);
  }

  EngineFeedback hint(String itemId) {
    log.hint();
    return EngineFeedback(FeedbackKind.hint, targetId: correctZoneFor(itemId).id);
  }
}
