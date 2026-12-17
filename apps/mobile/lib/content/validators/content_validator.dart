import '../../core/art/visual_keys.dart';
import '../../game_engines/engine_registry.dart';
import '../models/content_models.dart';

/// Validador de la Content Factory. Lo usan las pruebas y la CLI
/// `dart run tools/content_validation/validate.dart`. Es puro (sin Flutter) para ser reutilizable.
class ValidationIssue {
  ValidationIssue(this.severity, this.where, this.message);
  final String severity; // error | warning
  final String where, message;
  @override
  String toString() => '[$severity] $where: $message';
}

final _semver = RegExp(r'^\d+\.\d+\.\d+$');
const _skills = {
  'colors', 'counting', 'classification', 'visual_memory', 'coordination', 'sequences',
  'logic', 'vocabulary', 'culture', 'spatial',
};
const _reviewValues = {'draft', 'reviewed', 'approved', 'not_applicable'};

class ContentValidator {
  ContentValidator({required this.bundledAssets, required this.assetManifestIds});

  /// Rutas de archivos existentes en el paquete (para detectar recursos faltantes).
  final Set<String> bundledAssets;

  /// IDs registrados en assets/asset_manifest.json (procedencia y licencia).
  final Set<String> assetManifestIds;

  List<ValidationIssue> validateRaw(List<Map<String, dynamic>> worlds, Map<String, Map<String, dynamic>> activities) {
    final issues = <ValidationIssue>[];
    void err(String w, String m) => issues.add(ValidationIssue('error', w, m));
    void warn(String w, String m) => issues.add(ValidationIssue('warning', w, m));

    final worldIds = <String>{};
    final stampIds = <String>{};
    final referencedActivities = <String>{};
    for (final wj in worlds) {
      final wid = wj['world_id'];
      if (wid is! String) {
        err('world', 'world_id requerido');
        continue;
      }
      if (!worldIds.add(wid)) err(wid, 'world_id duplicado');
      for (final f in ['version', 'schema_version', 'title', 'access_type', 'minimum_age', 'maximum_age', 'activities', 'stamps', 'review']) {
        if (!wj.containsKey(f)) err(wid, 'campo requerido: $f');
      }
      if (wj['version'] is String && !_semver.hasMatch(wj['version'] as String)) err(wid, 'version no es semver');
      if (wj['schema_version'] is int && (wj['schema_version'] as int) > supportedSchemaVersion) {
        err(wid, 'schema_version ${wj['schema_version']} no soportada por esta app (máx $supportedSchemaVersion)');
      }
      final access = wj['access_type'];
      if (access != 'free' && access != 'premium') err(wid, 'access_type inválido');
      if (access == 'premium' && (wj['product_id'] is! String)) err(wid, 'mundo premium sin product_id');
      for (final s in (wj['stamps'] as List? ?? const [])) {
        final sid = (s as Map)['id'];
        if (sid is! String || !stampIds.add(sid)) err(wid, 'stamp id inválido o duplicado: $sid');
      }
      for (final a in (wj['activities'] as List? ?? const [])) {
        if (!referencedActivities.add(a as String)) err(wid, 'actividad listada dos veces: $a');
        if (!activities.containsKey(a)) err(wid, 'actividad sin archivo: $a');
      }
    }

    final activityIds = <String>{};
    for (final entry in activities.entries) {
      final a = entry.value;
      final id = a['id'];
      final where = 'activity:${entry.key}';
      if (id != entry.key) err(where, 'id no coincide con el nombre de archivo');
      if (!activityIds.add('$id')) err(where, 'id duplicado');
      for (final f in [
        'world_id', 'engine_id', 'version', 'title', 'age_min', 'age_max', 'skills', 'objective', 'icon', 'narration',
        'difficulty', 'engine_config', 'visual_assets', 'audio_assets', 'reward', 'review', 'estimated_minutes',
      ]) {
        if (!a.containsKey(f)) err(where, 'campo requerido: $f');
      }
      if (issues.any((i) => i.where == where && i.severity == 'error')) continue;
      if (!worldIds.contains(a['world_id'])) err(where, 'world_id inexistente');
      if (!referencedActivities.contains(id)) warn(where, 'actividad no listada en su mundo');
      if (!_semver.hasMatch(a['version'] as String)) err(where, 'version no es semver');
      final title = a['title'] as Map;
      if (!title.containsKey('es')) err(where, 'título en español requerido');
      final ageMin = a['age_min'] as int, ageMax = a['age_max'] as int;
      if (ageMin < 2 || ageMax > 6 || ageMin > ageMax) err(where, 'rango de edad fuera de 2..6');
      final mins = (a['estimated_minutes'] as num).toDouble();
      if (mins < 1 || mins > 3) warn(where, 'duración fuera del rango recomendado de 1 a 3 minutos');
      for (final s in a['skills'] as List) {
        if (!_skills.contains(s)) err(where, 'habilidad desconocida: $s');
      }
      // Motor y su configuración (incluye validación de respuestas correctas).
      final spec = engineSpecs[a['engine_id']];
      if (spec == null) {
        err(where, 'motor no disponible: ${a['engine_id']}');
      } else {
        for (final e in spec.validateConfig(Map<String, dynamic>.from(a['engine_config'] as Map))) {
          err(where, 'engine_config: $e');
        }
        final def = (a['difficulty'] as Map)['default'];
        if (def is! int || def < 1 || def > spec.maxDifficulty) err(where, 'dificultad por defecto fuera de rango');
      }
      // Recompensa
      if (!stampIds.contains((a['reward'] as Map)['stamp_id'])) err(where, 'stamp de recompensa inexistente');
      // Recursos visuales: existen y tienen procedencia registrada.
      final visuals = <String>{...List<String>.from(a['visual_assets'] as List), a['icon'] as String};
      for (final v in visuals) {
        if (!VisualKeys.exists(v, bundledAssets: bundledAssets)) err(where, 'recurso visual faltante: $v');
        final baseId = v.split(':').take(2).join(':');
        if (!assetManifestIds.contains(baseId)) err(where, 'recurso sin registro de procedencia/licencia: $baseId');
      }
      for (final v in _visualsInConfig(a['engine_config'])) {
        if (!visuals.contains(v)) err(where, 'engine_config usa visual no declarado en visual_assets: $v');
      }
      // Audio
      for (final au in a['audio_assets'] as List) {
        if (!bundledAssets.contains(au)) err(where, 'audio faltante: $au');
      }
      final narr = a['narration'] as List;
      final keys = {for (final n in narr) (n as Map)['key']};
      for (final k in ['intro', 'hint', 'success']) {
        if (!keys.contains(k)) err(where, 'narración requerida: $k');
      }
      for (final n in narr) {
        final audio = (n as Map)['audio'];
        if (audio == null) {
          warn(where, 'narración ${n['id']} sin audio grabado (se muestra subtítulo)');
        } else if (!bundledAssets.contains(audio)) {
          err(where, 'audio de narración faltante: $audio');
        }
      }
      // Revisión
      final review = a['review'] as Map;
      for (final k in ['pedagogy', 'culture']) {
        if (!_reviewValues.contains(review[k])) err(where, 'review.$k inválido');
      }
      if (review['approval'] == 'approved' && (review['pedagogy'] != 'approved')) {
        err(where, 'no puede aprobarse sin revisión pedagógica aprobada');
      }
      if (review['approval'] != 'approved') warn(where, 'contenido no aprobado para publicación (${review['approval']})');
    }
    return issues;
  }

  static Iterable<String> _visualsInConfig(Object? node) sync* {
    if (node is Map) {
      for (final e in node.entries) {
        if ((e.key == 'visual' || e.key == 'image' || e.key == 'object_visual') && e.value is String) yield e.value as String;
        yield* _visualsInConfig(e.value);
      }
    } else if (node is List) {
      for (final x in node) {
        yield* _visualsInConfig(x);
      }
    }
  }
}
