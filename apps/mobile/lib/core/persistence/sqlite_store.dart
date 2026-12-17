import 'package:path/path.dart' as p;
import 'package:sqflite/sqflite.dart';

import '../../integrations/purchases/entitlements.dart';
import 'local_store.dart';
import 'models.dart';

/// Persistencia SQLite (Android/iOS). En pruebas se inyecta `databaseFactoryFfi`.
class SqliteLocalStore implements LocalStore {
  SqliteLocalStore({DatabaseFactory? factory, this.fileName = 'magico_mexico.db'}) : _factory = factory ?? databaseFactory;

  final DatabaseFactory _factory;
  final String fileName;
  Database? _db;

  static const schemaVersion = 1;

  /// Migraciones incrementales. Nunca editar una migración publicada: agregar la siguiente.
  static final Map<int, List<String>> migrations = {
    1: [
      '''CREATE TABLE child_profiles (id TEXT PRIMARY KEY, avatar TEXT NOT NULL, age_band TEXT NOT NULL,
           nickname TEXT, created_at TEXT NOT NULL)''',
      '''CREATE TABLE activity_results (id TEXT PRIMARY KEY, profile_id TEXT NOT NULL REFERENCES child_profiles(id) ON DELETE CASCADE,
           activity_id TEXT NOT NULL, world_id TEXT NOT NULL, difficulty INTEGER NOT NULL, completed INTEGER NOT NULL,
           attempts INTEGER NOT NULL, errors INTEGER NOT NULL, hints INTEGER NOT NULL, duration_s INTEGER NOT NULL,
           finished_at TEXT NOT NULL)''',
      'CREATE INDEX ix_results_profile ON activity_results(profile_id, activity_id, finished_at)',
      '''CREATE TABLE stamps (profile_id TEXT NOT NULL REFERENCES child_profiles(id) ON DELETE CASCADE, stamp_id TEXT NOT NULL,
           earned_at TEXT NOT NULL, PRIMARY KEY (profile_id, stamp_id))''',
      'CREATE TABLE settings (key TEXT PRIMARY KEY, value TEXT NOT NULL)',
      '''CREATE TABLE store_transactions (transaction_id TEXT PRIMARY KEY, product_id TEXT NOT NULL, kind TEXT NOT NULL,
           state TEXT NOT NULL, purchased_at TEXT NOT NULL, expires_at TEXT, verified INTEGER NOT NULL)''',
    ],
  };

  Database get db => _db ?? (throw StateError('Store no abierto'));

  @override
  Future<void> open() async {
    final dir = await _factory.getDatabasesPath();
    _db = await _factory.openDatabase(
      p.join(dir, fileName),
      options: OpenDatabaseOptions(
        version: schemaVersion,
        onConfigure: (db) => db.execute('PRAGMA foreign_keys = ON'),
        onCreate: (db, v) => _migrate(db, 0, v),
        onUpgrade: _migrate,
      ),
    );
  }

  static Future<void> _migrate(Database db, int from, int to) async {
    for (var v = from + 1; v <= to; v++) {
      final batch = db.batch();
      for (final sql in migrations[v]!) {
        batch.execute(sql);
      }
      await batch.commit(noResult: true);
    }
  }

  @override
  Future<void> close() async {
    await _db?.close();
    _db = null;
  }

  @override
  Future<List<ChildProfile>> profiles() async =>
      (await db.query('child_profiles', orderBy: 'created_at')).map(ChildProfile.fromRow).toList();

  @override
  Future<void> saveProfile(ChildProfile p) async =>
      db.insert('child_profiles', p.toRow(), conflictAlgorithm: ConflictAlgorithm.replace);

  @override
  Future<void> deleteProfile(String id) async => db.delete('child_profiles', where: 'id = ?', whereArgs: [id]);

  @override
  Future<void> addResult(ActivityResult r) async => db.insert('activity_results', r.toRow());

  @override
  Future<List<ActivityResult>> results(String profileId, {String? activityId}) async {
    final rows = await db.query('activity_results',
        where: activityId == null ? 'profile_id = ?' : 'profile_id = ? AND activity_id = ?',
        whereArgs: [profileId, ?activityId],
        orderBy: 'finished_at');
    return rows.map(ActivityResult.fromRow).toList();
  }

  @override
  Future<bool> awardStamp(String profileId, String stampId, DateTime at) async {
    final n = await db.insert('stamps', {'profile_id': profileId, 'stamp_id': stampId, 'earned_at': at.toIso8601String()},
        conflictAlgorithm: ConflictAlgorithm.ignore);
    return n > 0;
  }

  @override
  Future<List<EarnedStamp>> stamps(String profileId) async => (await db.query('stamps', where: 'profile_id = ?', whereArgs: [profileId]))
      .map((r) => EarnedStamp(profileId: profileId, stampId: r['stamp_id'] as String, earnedAt: DateTime.parse(r['earned_at'] as String)))
      .toList();

  @override
  Future<Map<String, String>> settings() async =>
      {for (final r in await db.query('settings')) r['key'] as String: r['value'] as String};

  @override
  Future<void> putSetting(String key, String value) async =>
      db.insert('settings', {'key': key, 'value': value}, conflictAlgorithm: ConflictAlgorithm.replace);

  @override
  Future<List<StoreTransaction>> transactions() async =>
      (await db.query('store_transactions')).map(StoreTransaction.fromRow).toList();

  @override
  Future<void> upsertTransaction(StoreTransaction t) async =>
      db.insert('store_transactions', t.toRow(), conflictAlgorithm: ConflictAlgorithm.replace);

  @override
  Future<void> wipeAll() async {
    await db.transaction((tx) async {
      for (final t in ['stamps', 'activity_results', 'child_profiles', 'settings', 'store_transactions']) {
        await tx.delete(t);
      }
    });
  }
}
