import 'dart:math';

/// Entidades locales. Minimización de datos: sin nombre real, fecha de nacimiento,
/// foto, correo ni ubicación. Identificadores aleatorios locales.
String newLocalId([Random? rnd]) {
  final r = rnd ?? Random.secure();
  return List.generate(16, (_) => r.nextInt(16).toRadixString(16)).join();
}

enum AgeBand { twoToThree, threeToFour, fourToFive, fiveToSix }

class ChildProfile {
  const ChildProfile({required this.id, required this.avatar, required this.ageBand, this.nickname, required this.createdAt});
  final String id;
  final String avatar; // id de personaje: milo | ...
  final AgeBand ageBand;
  final String? nickname; // opcional; nunca se exige
  final DateTime createdAt;

  Map<String, Object?> toRow() => {
        'id': id,
        'avatar': avatar,
        'age_band': ageBand.name,
        'nickname': nickname,
        'created_at': createdAt.toIso8601String(),
      };

  static ChildProfile fromRow(Map<String, Object?> r) => ChildProfile(
        id: r['id'] as String,
        avatar: r['avatar'] as String,
        ageBand: AgeBand.values.byName(r['age_band'] as String),
        nickname: r['nickname'] as String?,
        createdAt: DateTime.parse(r['created_at'] as String),
      );
}

/// Resultado de una sesión de actividad (ActivitySession + ActivityResult).
class ActivityResult {
  const ActivityResult({
    required this.id,
    required this.profileId,
    required this.activityId,
    required this.worldId,
    required this.difficulty,
    required this.completed,
    required this.attempts,
    required this.errors,
    required this.hints,
    required this.durationSeconds,
    required this.finishedAt,
  });
  final String id, profileId, activityId, worldId;
  final int difficulty, attempts, errors, hints, durationSeconds;
  final bool completed;
  final DateTime finishedAt;

  double get accuracy => attempts == 0 ? 0 : (attempts - errors) / attempts;

  Map<String, Object?> toRow() => {
        'id': id,
        'profile_id': profileId,
        'activity_id': activityId,
        'world_id': worldId,
        'difficulty': difficulty,
        'completed': completed ? 1 : 0,
        'attempts': attempts,
        'errors': errors,
        'hints': hints,
        'duration_s': durationSeconds,
        'finished_at': finishedAt.toIso8601String(),
      };

  static ActivityResult fromRow(Map<String, Object?> r) => ActivityResult(
        id: r['id'] as String,
        profileId: r['profile_id'] as String,
        activityId: r['activity_id'] as String,
        worldId: r['world_id'] as String,
        difficulty: r['difficulty'] as int,
        completed: r['completed'] == 1,
        attempts: r['attempts'] as int,
        errors: r['errors'] as int,
        hints: r['hints'] as int,
        durationSeconds: r['duration_s'] as int,
        finishedAt: DateTime.parse(r['finished_at'] as String),
      );
}

class EarnedStamp {
  const EarnedStamp({required this.profileId, required this.stampId, required this.earnedAt});
  final String profileId, stampId;
  final DateTime earnedAt;
}

/// Ajustes parentales/app (AppSettings + ParentSettings).
class AppSettings {
  const AppSettings({
    this.soundOn = true,
    this.musicVolume = 0.6,
    this.sfxVolume = 0.8,
    this.reduceMotion = false,
    this.dailyLimitMinutes = 20,
    this.language = 'es',
    this.dragAssist = true,
  });
  final bool soundOn, reduceMotion, dragAssist;
  final double musicVolume, sfxVolume;
  final int dailyLimitMinutes; // 0 = sin límite
  final String language;

  AppSettings copyWith({bool? soundOn, double? musicVolume, double? sfxVolume, bool? reduceMotion, int? dailyLimitMinutes, String? language, bool? dragAssist}) =>
      AppSettings(
        soundOn: soundOn ?? this.soundOn,
        musicVolume: musicVolume ?? this.musicVolume,
        sfxVolume: sfxVolume ?? this.sfxVolume,
        reduceMotion: reduceMotion ?? this.reduceMotion,
        dailyLimitMinutes: dailyLimitMinutes ?? this.dailyLimitMinutes,
        language: language ?? this.language,
        dragAssist: dragAssist ?? this.dragAssist,
      );

  Map<String, String> toMap() => {
        'sound_on': '$soundOn',
        'music_volume': '$musicVolume',
        'sfx_volume': '$sfxVolume',
        'reduce_motion': '$reduceMotion',
        'daily_limit_minutes': '$dailyLimitMinutes',
        'language': language,
        'drag_assist': '$dragAssist',
      };

  static AppSettings fromMap(Map<String, String> m) {
    const d = AppSettings();
    return AppSettings(
      soundOn: (m['sound_on'] ?? '${d.soundOn}') == 'true',
      musicVolume: double.tryParse(m['music_volume'] ?? '') ?? d.musicVolume,
      sfxVolume: double.tryParse(m['sfx_volume'] ?? '') ?? d.sfxVolume,
      reduceMotion: (m['reduce_motion'] ?? 'false') == 'true',
      dailyLimitMinutes: int.tryParse(m['daily_limit_minutes'] ?? '') ?? d.dailyLimitMinutes,
      language: m['language'] ?? d.language,
      dragAssist: (m['drag_assist'] ?? 'true') == 'true',
    );
  }
}
