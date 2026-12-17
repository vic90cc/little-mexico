import 'dart:async';

import 'package:flutter/foundation.dart';

import '../content/models/content_models.dart';
import '../core/audio/audio_service.dart';
import '../core/persistence/local_store.dart';
import '../core/persistence/models.dart';
import '../features/adaptive_learning/difficulty_policy.dart';
import '../game_engines/common/engine_contract.dart';
import '../game_engines/engine_registry.dart';
import '../integrations/purchases/entitlements.dart';
import '../integrations/purchases/purchase_provider.dart';

/// Estado global de la app (ChangeNotifier simple, sin dependencias externas).
class AppController extends ChangeNotifier {
  AppController({
    required this.store,
    required this.catalog,
    required this.purchases,
    required this.audio,
    DateTime Function()? clock,
    this.enableTimers = true,
    this.ambientEffects = true,
  }) : clock = clock ?? DateTime.now;

  final LocalStore store;
  final ContentCatalog catalog;
  final PurchaseProvider purchases;
  final AudioService audio;
  final DateTime Function() clock;
  final bool enableTimers;

  /// Capa ambiental de Flame (desactivada en pruebas automatizadas).
  final bool ambientEffects;
  final _policy = const DifficultyPolicy();

  AppSettings settings = const AppSettings();
  List<ChildProfile> profiles = [];
  ChildProfile? active;
  Set<String> earnedStamps = {};
  Entitlements entitlements = const Entitlements(ownedWorlds: {}, subscriptionActiveUntil: null);
  bool ready = false;

  // ---------- Tiempo de juego ----------
  Timer? _ticker;
  bool _childAreaVisible = false;
  int playedSecondsToday = 0;
  bool get timeUp => settings.dailyLimitMinutes > 0 && playedSecondsToday >= settings.dailyLimitMinutes * 60;
  String get _todayKey {
    final d = clock();
    return 'play_seconds_${d.year}-${d.month.toString().padLeft(2, '0')}-${d.day.toString().padLeft(2, '0')}';
  }

  Future<void> init() async {
    await store.open();
    final s = await store.settings();
    settings = AppSettings.fromMap(s);
    playedSecondsToday = int.tryParse(s[_todayKey] ?? '') ?? 0;
    profiles = await store.profiles();
    entitlements = resolveEntitlements(await store.transactions());
    _applyAudio();
    ready = true;
    notifyListeners();
  }

  void _applyAudio() =>
      audio.configure(enabled: settings.soundOn, sfxVolume: settings.sfxVolume, musicVolume: settings.musicVolume);

  // ---------- Perfiles ----------
  Future<ChildProfile> createProfile({String avatar = 'turquoise', AgeBand ageBand = AgeBand.threeToFour, String? nickname}) async {
    final p = ChildProfile(id: newLocalId(), avatar: avatar, ageBand: ageBand, nickname: nickname?.trim().isEmpty ?? true ? null : nickname!.trim(), createdAt: clock());
    await store.saveProfile(p);
    profiles = await store.profiles();
    await store.awardStamp(p.id, 'stamp_milo_friend', clock()); // estampa de bienvenida
    notifyListeners();
    return p;
  }

  Future<void> selectProfile(ChildProfile p) async {
    active = p;
    earnedStamps = (await store.stamps(p.id)).map((s) => s.stampId).toSet();
    notifyListeners();
  }

  Future<void> deleteProfile(String id) async {
    await store.deleteProfile(id);
    profiles = await store.profiles();
    if (active?.id == id) {
      active = null;
      earnedStamps = {};
    }
    notifyListeners();
  }

  Future<void> wipeAllData() async {
    await store.wipeAll();
    profiles = [];
    active = null;
    earnedStamps = {};
    settings = const AppSettings();
    playedSecondsToday = 0;
    entitlements = resolveEntitlements(const []);
    _applyAudio();
    notifyListeners();
  }

  // ---------- Actividades ----------
  bool canAccessWorld(String worldId) =>
      entitlements.canAccessWorld(worldId, isFree: catalog.world(worldId).isFree, now: clock());

  Future<int> difficultyFor(ActivityConfig a) async {
    final spec = engineSpecs[a.engineId]!;
    final history = active == null ? <ActivityResult>[] : await store.results(active!.id, activityId: a.id);
    return _policy.next(defaultLevel: a.defaultDifficulty, maxLevel: spec.maxDifficulty, history: history);
  }

  /// Registra el resultado y otorga la estampa. Devuelve true si la estampa es nueva.
  Future<bool> recordActivity({
    required ActivityConfig activity,
    required int difficulty,
    required AttemptLog log,
    required bool completed,
    required Duration duration,
  }) async {
    final profile = active;
    if (profile == null) return false;
    await store.addResult(ActivityResult(
      id: newLocalId(),
      profileId: profile.id,
      activityId: activity.id,
      worldId: activity.worldId,
      difficulty: difficulty,
      completed: completed,
      attempts: log.attempts,
      errors: log.errors,
      hints: log.hintsUsed,
      durationSeconds: duration.inSeconds,
      finishedAt: clock(),
    ));
    var isNew = false;
    if (completed) {
      isNew = await store.awardStamp(profile.id, activity.rewardStampId, clock());
      earnedStamps.add(activity.rewardStampId);
    }
    notifyListeners();
    return isNew;
  }

  // ---------- Ajustes ----------
  Future<void> updateSettings(AppSettings s) async {
    settings = s;
    for (final e in s.toMap().entries) {
      await store.putSetting(e.key, e.value);
    }
    _applyAudio();
    notifyListeners();
  }

  // ---------- Compras (sólo desde el área parental) ----------
  Future<PurchaseOutcome> buy(String productId) async {
    final out = await purchases.buy(productId);
    if (out.transaction != null) await store.upsertTransaction(out.transaction!);
    entitlements = resolveEntitlements(await store.transactions());
    notifyListeners();
    return out;
  }

  Future<int> restorePurchases() async {
    final txs = await purchases.restore();
    for (final t in txs) {
      await store.upsertTransaction(t);
    }
    entitlements = resolveEntitlements(await store.transactions());
    notifyListeners();
    return txs.length;
  }

  // ---------- Reloj de juego ----------
  void setChildAreaVisible(bool visible) {
    _childAreaVisible = visible;
    if (!enableTimers) return;
    _ticker?.cancel();
    if (visible) _ticker = Timer.periodic(const Duration(seconds: 15), (_) => addPlayTime(15));
  }

  Future<void> addPlayTime(int seconds) async {
    if (!_childAreaVisible) return;
    final wasUp = timeUp;
    playedSecondsToday += seconds;
    await store.putSetting(_todayKey, '$playedSecondsToday');
    if (timeUp != wasUp) notifyListeners();
  }

  /// El adulto concede tiempo extra (desde el área parental).
  Future<void> grantExtraMinutes(int minutes) async {
    playedSecondsToday = (playedSecondsToday - minutes * 60).clamp(0, 1 << 30);
    await store.putSetting(_todayKey, '$playedSecondsToday');
    notifyListeners();
  }

  @override
  void dispose() {
    _ticker?.cancel();
    super.dispose();
  }
}
