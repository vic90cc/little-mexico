/// Resolución de derechos de acceso (PurchaseEntitlement).
///
/// Reglas (heredadas del prototipo y ampliadas a paquetes):
/// - Solo transacciones `purchased` y verificadas otorgan acceso.
/// - `pending` no otorga acceso; `refunded`/`revoked` retiran SOLO lo que esa transacción daba.
/// - Si otro producto válido cubre el mismo mundo, el acceso se conserva.
/// - Duplicados (mismo dedupeKey) se cuentan una vez; gana el último estado reportado.
/// - Productos retirados del catálogo siguen otorgando acceso (compras previas no caducan).
/// - Productos desconocidos no otorgan nada y se reportan como anomalía.
/// - Suscripciones: no forman parte del MVP; se ignoran y reportan.
/// - Los derechos NUNCA tocan el progreso educativo (vive en otro almacén).
library;

import 'catalog.dart';
import 'transactions.dart';

class Entitlements {
  const Entitlements({required this.sources, this.anomalies = const [], this.catalogVersion});

  /// mundo → transacciones válidas que lo otorgan.
  final Map<String, Set<String>> sources;
  final List<String> anomalies;
  final String? catalogVersion;

  static const empty = Entitlements(sources: {});

  Set<String> get ownedWorlds => sources.keys.toSet();

  bool owns(String worldId) => sources.containsKey(worldId);

  bool canAccess(World world) => world.isFree || owns(world.worldId);

  // ---- Snapshot para acceso offline ----
  Map<String, Object?> toJson() => {
        'catalog_version': catalogVersion,
        'sources': {for (final e in sources.entries) e.key: (e.value.toList()..sort())},
      };

  static Entitlements fromJson(Map<String, Object?> j) => Entitlements(
        catalogVersion: j['catalog_version'] as String?,
        sources: {
          for (final e in (j['sources'] as Map).entries) e.key as String: Set<String>.from(e.value as List),
        },
      );
}

Entitlements resolveEntitlements(ProductCatalog catalog, Iterable<StoreTransaction> txs) {
  final latest = <String, StoreTransaction>{};
  for (final t in txs) {
    latest[t.dedupeKey] = t; // la última versión de cada transacción gana
  }
  final sources = <String, Set<String>>{};
  final anomalies = <String>[];
  for (final t in latest.values) {
    if (t.state != TxState.purchased || !t.verified) continue;
    final p = catalog.products[t.productId];
    if (p == null) {
      anomalies.add('producto desconocido: ${t.productId} (${t.dedupeKey})');
      continue;
    }
    if (p.kind == ProductKind.subscription) {
      anomalies.add('suscripción ignorada en MVP: ${t.productId}');
      continue;
    }
    for (final w in p.worldIds) {
      (sources[w] ??= <String>{}).add(t.dedupeKey);
    }
  }
  return Entitlements(sources: sources, anomalies: anomalies, catalogVersion: catalog.version);
}
