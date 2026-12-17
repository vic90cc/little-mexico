import '../../integrations/purchases/entitlements.dart';
import 'models.dart';

/// Puerto de persistencia local (offline-first). Implementaciones: SQLite y memoria.
abstract interface class LocalStore {
  Future<void> open();
  Future<void> close();

  Future<List<ChildProfile>> profiles();
  Future<void> saveProfile(ChildProfile p);

  /// Elimina el perfil y TODO su progreso.
  Future<void> deleteProfile(String id);

  Future<void> addResult(ActivityResult r);
  Future<List<ActivityResult>> results(String profileId, {String? activityId});

  /// Idempotente: devuelve true sólo si la estampa es nueva.
  Future<bool> awardStamp(String profileId, String stampId, DateTime at);
  Future<List<EarnedStamp>> stamps(String profileId);

  Future<Map<String, String>> settings();
  Future<void> putSetting(String key, String value);

  Future<List<StoreTransaction>> transactions();
  Future<void> upsertTransaction(StoreTransaction t);

  /// Borrado completo de datos locales (derecho de cancelación).
  Future<void> wipeAll();
}

class MemoryLocalStore implements LocalStore {
  final _profiles = <String, ChildProfile>{};
  final _results = <ActivityResult>[];
  final _stamps = <String, EarnedStamp>{};
  final _settings = <String, String>{};
  final _tx = <String, StoreTransaction>{};

  @override
  Future<void> open() async {}
  @override
  Future<void> close() async {}
  @override
  Future<List<ChildProfile>> profiles() async => _profiles.values.toList()..sort((a, b) => a.createdAt.compareTo(b.createdAt));
  @override
  Future<void> saveProfile(ChildProfile p) async => _profiles[p.id] = p;
  @override
  Future<void> deleteProfile(String id) async {
    _profiles.remove(id);
    _results.removeWhere((r) => r.profileId == id);
    _stamps.removeWhere((k, v) => v.profileId == id);
  }

  @override
  Future<void> addResult(ActivityResult r) async => _results.add(r);
  @override
  Future<List<ActivityResult>> results(String profileId, {String? activityId}) async => _results
      .where((r) => r.profileId == profileId && (activityId == null || r.activityId == activityId))
      .toList()
    ..sort((a, b) => a.finishedAt.compareTo(b.finishedAt));
  @override
  Future<bool> awardStamp(String profileId, String stampId, DateTime at) async {
    final key = '$profileId/$stampId';
    if (_stamps.containsKey(key)) return false;
    _stamps[key] = EarnedStamp(profileId: profileId, stampId: stampId, earnedAt: at);
    return true;
  }

  @override
  Future<List<EarnedStamp>> stamps(String profileId) async => _stamps.values.where((s) => s.profileId == profileId).toList();
  @override
  Future<Map<String, String>> settings() async => Map.of(_settings);
  @override
  Future<void> putSetting(String key, String value) async => _settings[key] = value;
  @override
  Future<List<StoreTransaction>> transactions() async => _tx.values.toList();
  @override
  Future<void> upsertTransaction(StoreTransaction t) async => _tx[t.transactionId] = t;
  @override
  Future<void> wipeAll() async {
    _profiles.clear();
    _results.clear();
    _stamps.clear();
    _settings.clear();
    _tx.clear();
  }
}
