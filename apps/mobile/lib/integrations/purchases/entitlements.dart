/// Lógica pura de derechos de acceso (entitlements). Sin dependencias de tienda.
library;

enum ProductKind { nonConsumable, subscription }

enum TxState { purchased, pending, refunded, revoked }

/// Catálogo de productos (IDs deben coincidir con Play Console / App Store Connect).
abstract final class Products {
  static const worldMexicanKitchen = 'world_mexican_kitchen';
  static const passportMonthly = 'magic_passport_monthly';
  static const passportAnnual = 'magic_passport_annual';
  static const subscriptions = {passportMonthly, passportAnnual};

  static ProductKind kindOf(String productId) =>
      subscriptions.contains(productId) ? ProductKind.subscription : ProductKind.nonConsumable;

  /// Mundo que desbloquea cada compra individual.
  static const worldForProduct = {worldMexicanKitchen: 'mexican_kitchen'};
}

class StoreTransaction {
  const StoreTransaction({
    required this.transactionId,
    required this.productId,
    required this.state,
    required this.purchasedAt,
    this.expiresAt,
    this.verified = false,
  });

  final String transactionId, productId;
  final TxState state;
  final DateTime purchasedAt;
  final DateTime? expiresAt; // sólo suscripciones
  final bool verified; // validación de recibo (servidor/tienda); el mock marca true

  ProductKind get kind => Products.kindOf(productId);

  Map<String, Object?> toRow() => {
        'transaction_id': transactionId,
        'product_id': productId,
        'kind': kind.name,
        'state': state.name,
        'purchased_at': purchasedAt.toIso8601String(),
        'expires_at': expiresAt?.toIso8601String(),
        'verified': verified ? 1 : 0,
      };

  static StoreTransaction fromRow(Map<String, Object?> r) => StoreTransaction(
        transactionId: r['transaction_id'] as String,
        productId: r['product_id'] as String,
        state: TxState.values.byName(r['state'] as String),
        purchasedAt: DateTime.parse(r['purchased_at'] as String),
        expiresAt: r['expires_at'] == null ? null : DateTime.parse(r['expires_at'] as String),
        verified: r['verified'] == 1,
      );
}

class Entitlements {
  const Entitlements({required this.ownedWorlds, required this.subscriptionActiveUntil});
  final Set<String> ownedWorlds; // compras permanentes
  final DateTime? subscriptionActiveUntil;

  bool subscriptionActive(DateTime now) => subscriptionActiveUntil != null && now.isBefore(subscriptionActiveUntil!);

  /// Reglas:
  /// - Mundos gratuitos: siempre.
  /// - Compra individual verificada y no reembolsada: permanente (aunque expire la suscripción).
  /// - Suscripción: todos los mundos premium mientras esté vigente.
  bool canAccessWorld(String worldId, {required bool isFree, required DateTime now}) =>
      isFree || ownedWorlds.contains(worldId) || subscriptionActive(now);
}

/// Calcula los derechos a partir del historial de transacciones.
/// Pendientes no otorgan acceso; reembolsadas/revocadas lo retiran; duplicados se ignoran.
Entitlements resolveEntitlements(Iterable<StoreTransaction> txs) {
  final byId = <String, StoreTransaction>{};
  for (final t in txs) {
    byId[t.transactionId] = t; // la última versión de cada transacción gana
  }
  final owned = <String>{};
  DateTime? subUntil;
  for (final t in byId.values) {
    if (t.state != TxState.purchased || !t.verified) continue;
    if (t.kind == ProductKind.nonConsumable) {
      final w = Products.worldForProduct[t.productId];
      if (w != null) owned.add(w);
    } else if (t.expiresAt != null && (subUntil == null || t.expiresAt!.isAfter(subUntil))) {
      subUntil = t.expiresAt;
    }
  }
  return Entitlements(ownedWorlds: owned, subscriptionActiveUntil: subUntil);
}
