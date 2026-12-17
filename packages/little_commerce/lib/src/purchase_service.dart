/// Coordinador de compras para la app: une catálogo, proveedor, almacén local y control parental.
library;

import 'dart:async';

import 'catalog.dart';
import 'entitlements.dart';
import 'purchase_advisor.dart';
import 'purchase_provider.dart';
import 'transactions.dart';

/// Almacén local de transacciones + snapshot de derechos (en la app: SQLite).
abstract interface class PurchaseStore {
  Future<List<StoreTransaction>> transactions();
  Future<void> upsert(StoreTransaction t);
  Future<Entitlements?> loadSnapshot();
  Future<void> saveSnapshot(Entitlements e);
}

class InMemoryPurchaseStore implements PurchaseStore {
  final Map<String, StoreTransaction> _txs = {};
  Map<String, Object?>? _snapshot;
  @override
  Future<List<StoreTransaction>> transactions() async => _txs.values.toList();
  @override
  Future<void> upsert(StoreTransaction t) async => _txs[t.dedupeKey] = t;
  @override
  Future<Entitlements?> loadSnapshot() async => _snapshot == null ? null : Entitlements.fromJson(_snapshot!);
  @override
  Future<void> saveSnapshot(Entitlements e) async => _snapshot = e.toJson();
}

/// Autorización emitida por la puerta parental. Caduca a los 5 minutos.
class ParentalApproval {
  const ParentalApproval(this.grantedAt);
  final DateTime grantedAt;
  static const ttl = Duration(minutes: 5);
  bool validAt(DateTime now) => !now.isBefore(grantedAt) && now.difference(grantedAt) <= ttl;
}

/// Resultado de restaurar compras (PurchaseRestoration).
class RestorationResult {
  const RestorationResult({required this.restoredWorlds, required this.newlyRestored});
  final Set<String> restoredWorlds;
  final Set<String> newlyRestored;
}

class PurchaseService {
  PurchaseService({required this.catalog, required this.provider, required this.store, DateTime Function()? clock})
      : _clock = clock ?? DateTime.now;

  final ProductCatalog catalog;
  final PurchaseProvider provider;
  final PurchaseStore store;
  final DateTime Function() _clock;
  StreamSubscription<StoreTransaction>? _sub;

  Entitlements entitlements = Entitlements.empty;

  /// Arranque offline: usa el snapshot local sin red; luego escucha actualizaciones de la tienda.
  Future<void> start() async {
    entitlements = await store.loadSnapshot() ?? resolveEntitlements(catalog, await store.transactions());
    _sub = provider.updates.listen(onStoreUpdate);
  }

  Future<void> stop() async => _sub?.cancel();

  Future<void> onStoreUpdate(StoreTransaction t) async {
    await store.upsert(t); // idempotente: misma clave reemplaza
    await _recompute();
  }

  Future<void> _recompute() async {
    entitlements = resolveEntitlements(catalog, await store.transactions());
    await store.saveSnapshot(entitlements);
  }

  bool canAccess(String worldId) => entitlements.canAccess(catalog.world(worldId));

  /// Compra desde el área parental. Requiere autorización vigente.
  /// Si el paquete incluye mundos ya adquiridos, exige `confirmedOverlap: true`.
  Future<PurchaseOutcome> buy(String productId, {required ParentalApproval? approval, bool confirmedOverlap = false}) async {
    if (approval == null || !approval.validAt(_clock())) return const PurchaseOutcome(PurchaseStatus.notAuthorized);
    final advice = advise(catalog, entitlements, productId);
    if (advice.recommendation == Recommendation.alreadyOwned) return const PurchaseOutcome(PurchaseStatus.alreadyOwned);
    if (!advice.canBuy) return const PurchaseOutcome(PurchaseStatus.notAvailable);
    if (advice.requiresOverlapConfirmation && !confirmedOverlap) {
      return PurchaseOutcome(PurchaseStatus.needsConfirmation,
          message: 'Ya tienes: ${advice.alreadyOwned.join(', ')}. Recibirías: ${advice.newWorlds.join(', ')}.');
    }
    final out = await provider.buy(productId);
    if (out.transaction != null) {
      await store.upsert(out.transaction!);
      await _recompute();
    }
    return out;
  }

  /// Restaura compras (nuevo dispositivo, reinstalación). No requiere puerta parental para LEER,
  /// pero el botón vive en el área parental.
  Future<RestorationResult> restore() async {
    final before = entitlements.ownedWorlds;
    for (final t in await provider.restore()) {
      await store.upsert(t);
    }
    await _recompute();
    final after = entitlements.ownedWorlds;
    return RestorationResult(restoredWorlds: after, newlyRestored: after.difference(before));
  }
}
