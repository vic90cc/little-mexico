/// Modelos de contenido (ver docs/CONTENT_SCHEMA.md). Inmutables y sin lógica de UI.
library;

const supportedSchemaVersion = 1;

class LocalizedText {
  const LocalizedText(this.values);
  final Map<String, String> values;
  String get es => values['es'] ?? values.values.first;
  String of(String lang) => values[lang] ?? es;
  static LocalizedText fromJson(Object? j) => LocalizedText(Map<String, String>.from(j as Map));
}

class Narration {
  const Narration({required this.id, required this.text, this.audio});
  final String id;
  final LocalizedText text;
  final String? audio; // ruta de audio; null = pendiente de grabar
  static Narration fromJson(Map j) =>
      Narration(id: j['id'] as String, text: LocalizedText.fromJson(j['text']), audio: j['audio'] as String?);
}

class ReviewStatus {
  const ReviewStatus({required this.pedagogy, required this.culture, required this.approval});
  final String pedagogy; // draft | reviewed | approved
  final String culture; // draft | reviewed | approved | not_applicable
  final String approval; // prototype | candidate | approved
  static ReviewStatus fromJson(Map j) =>
      ReviewStatus(pedagogy: j['pedagogy'] as String, culture: j['culture'] as String, approval: j['approval'] as String);
  bool get publishable => pedagogy == 'approved' && (culture == 'approved' || culture == 'not_applicable') && approval == 'approved';
}

class ActivityConfig {
  ActivityConfig({
    required this.id,
    required this.worldId,
    required this.engineId,
    required this.version,
    required this.title,
    required this.ageMin,
    required this.ageMax,
    required this.skills,
    required this.objective,
    required this.icon,
    required this.narration,
    required this.defaultDifficulty,
    required this.engineConfig,
    required this.visualAssets,
    required this.audioAssets,
    required this.rewardStampId,
    required this.review,
    required this.culturalRefs,
    required this.estimatedMinutes,
    required this.raw,
  });

  final String id, worldId, engineId, version, icon, rewardStampId;
  final LocalizedText title, objective;
  final int ageMin, ageMax, defaultDifficulty;
  final double estimatedMinutes;
  final List<String> skills, visualAssets, audioAssets, culturalRefs;
  final Map<String, Narration> narration; // intro | hint | success | ...
  final Map<String, dynamic> engineConfig;
  final ReviewStatus review;
  final Map<String, dynamic> raw;

  static ActivityConfig fromJson(Map<String, dynamic> j) => ActivityConfig(
        id: j['id'] as String,
        worldId: j['world_id'] as String,
        engineId: j['engine_id'] as String,
        version: j['version'] as String,
        title: LocalizedText.fromJson(j['title']),
        ageMin: j['age_min'] as int,
        ageMax: j['age_max'] as int,
        skills: List<String>.from(j['skills'] as List),
        objective: LocalizedText.fromJson(j['objective']),
        icon: j['icon'] as String,
        narration: {for (final n in j['narration'] as List) (n as Map)['key'] as String: Narration.fromJson(n)},
        defaultDifficulty: j['difficulty']['default'] as int,
        engineConfig: Map<String, dynamic>.from(j['engine_config'] as Map),
        visualAssets: List<String>.from(j['visual_assets'] as List),
        audioAssets: List<String>.from(j['audio_assets'] as List),
        rewardStampId: j['reward']['stamp_id'] as String,
        review: ReviewStatus.fromJson(j['review'] as Map),
        culturalRefs: List<String>.from(j['cultural_refs'] as List? ?? const []),
        estimatedMinutes: (j['estimated_minutes'] as num).toDouble(),
        raw: j,
      );
}

class StampDef {
  const StampDef({required this.id, required this.title, required this.category, required this.art, required this.color});
  final String id, category, art, color;
  final LocalizedText title;
  static StampDef fromJson(Map j) => StampDef(
      id: j['id'] as String,
      title: LocalizedText.fromJson(j['title']),
      category: j['category'] as String,
      art: j['art'] as String,
      color: j['color'] as String);
}

class WorldManifest {
  WorldManifest({
    required this.worldId,
    required this.version,
    required this.schemaVersion,
    required this.title,
    required this.accessType,
    required this.productId,
    required this.ageMin,
    required this.ageMax,
    required this.activityIds,
    required this.plannedActivities,
    required this.stamps,
    required this.review,
  });

  final String worldId, version, accessType;
  final String? productId;
  final int schemaVersion, ageMin, ageMax;
  final LocalizedText title;
  final List<String> activityIds;
  final List<String> plannedActivities;
  final List<StampDef> stamps;
  final ReviewStatus review;
  bool get isFree => accessType == 'free';

  static WorldManifest fromJson(Map<String, dynamic> j) => WorldManifest(
        worldId: j['world_id'] as String,
        version: j['version'] as String,
        schemaVersion: j['schema_version'] as int,
        title: LocalizedText.fromJson(j['title']),
        accessType: j['access_type'] as String,
        productId: j['product_id'] as String?,
        ageMin: j['minimum_age'] as int,
        ageMax: j['maximum_age'] as int,
        activityIds: List<String>.from(j['activities'] as List),
        plannedActivities: List<String>.from(j['planned_activities'] as List? ?? const []),
        stamps: [for (final s in j['stamps'] as List) StampDef.fromJson(s as Map)],
        review: ReviewStatus.fromJson(j['review'] as Map),
      );
}

class ContentCatalog {
  ContentCatalog(this.worlds, this.activities);
  final List<WorldManifest> worlds;
  final Map<String, ActivityConfig> activities;

  WorldManifest world(String id) => worlds.firstWhere((w) => w.worldId == id);
  List<ActivityConfig> activitiesOf(String worldId) =>
      world(worldId).activityIds.map((id) => activities[id]).whereType<ActivityConfig>().toList();
  Map<String, StampDef> get stamps => {for (final w in worlds) for (final s in w.stamps) s.id: s};
}
