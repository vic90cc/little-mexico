import 'dart:convert';
import 'dart:io';

import 'package:little_commerce/little_commerce.dart';
import 'package:test/test.dart';

final _catalogFile = File('../../business/catalog/catalog.json');

Map<String, dynamic> realJson() => jsonDecode(_catalogFile.readAsStringSync()) as Map<String, dynamic>;

/// Copia del catálogo real con TODOS los mundos lanzados y aprobados (solo para pruebas de compra).
Map<String, dynamic> releasedJson({Set<String>? only}) {
  final j = realJson();
  for (final w in (j['worlds'] as List).cast<Map<String, dynamic>>()) {
    if (only == null || only.contains(w['world_id'])) {
      w['status'] = 'released';
      w['approvals'] = {'cultural': 'approved', 'pedagogical': 'approved'};
    }
  }
  return j;
}

ProductCatalog released({Set<String>? only}) => ProductCatalog.fromJson(releasedJson(only: only));

final t0 = DateTime.utc(2027, 1, 10, 12);
final ok = ParentalApproval(t0);

Future<(PurchaseService, MockPurchaseProvider, InMemoryPurchaseStore)> setup(ProductCatalog c, {String currency = 'USD', Set<String> unavailable = const {}}) async {
  final p = MockPurchaseProvider(c, currency: currency, clock: () => t0, unavailableInStore: unavailable);
  final s = InMemoryPurchaseStore();
  final svc = PurchaseService(catalog: c, provider: p, store: s, clock: () => t0);
  await svc.start();
  return (svc, p, s);
}

Future<void> flush() => Future<void>.delayed(Duration.zero);

void main() {
  group('Catálogo (manifiesto comercial)', () {
    test('el catálogo REAL es válido: 13 mundos, 1 gratis, 12 individuales, 5 paquetes', () {
      final c = ProductCatalog.fromJson(realJson());
      expect(c.worlds.length, 13);
      expect(c.worlds.values.where((w) => w.isFree).map((w) => w.worldId), ['magical_village']);
      expect(c.products.values.where((p) => p.kind == ProductKind.world).length, 12);
      expect(c.products.values.where((p) => p.isBundle).length, 5);
      expect(c.subscriptionsEnabled, isFalse);
    });

    test('hoy NADA es comprable: todo es «Próximamente» porque no hay contenido lanzado', () {
      final c = ProductCatalog.fromJson(realJson());
      for (final id in c.products.keys) {
        expect(c.availability(id), ProductAvailability.comingSoon, reason: id);
      }
    });

    test('product IDs independientes de world IDs y mapeo único por tienda', () {
      final c = ProductCatalog.fromJson(realJson());
      for (final p in c.products.values) {
        expect(c.worlds.containsKey(p.productId), isFalse);
        expect(c.byStoreId(Store.google, p.storeIds[Store.google]!)!.productId, p.productId);
        expect(c.byStoreId(Store.apple, p.storeIds[Store.apple]!)!.productId, p.productId);
      }
    });

    test('precios de referencia = hipótesis del Strategic Update v2', () {
      final c = ProductCatalog.fromJson(realJson());
      expect(c.referencePrice('world_mexican_kitchen', 'USD'), 4.99);
      expect(c.referencePrice('world_mexican_kitchen', 'MXN'), 89);
      expect(c.referencePrice('bundle_spanish_explorer', 'USD'), 8.99);
      expect(c.referencePrice('bundle_family_traditions', 'MXN'), 229);
      expect(c.referencePrice('collection_mexican_adventures', 'USD'), 22.99);
      expect(c.referencePrice('collection_grand_mexico', 'MXN'), 699);
      expect(c.products['collection_grand_mexico']!.worldIds.length, 12);
    });

    Map<String, dynamic> withProduct(Map<String, dynamic> p) {
      final j = realJson();
      (j['products'] as List).add(p);
      return j;
    }

    final bad = <String, Map<String, dynamic>>{
      'mundo inexistente': {'product_id': 'x1', 'type': 'non_consumable', 'kind': 'world', 'price_tier': 'single', 'world_ids': ['atlantis'], 'store_ids': {'google': 'x1'}},
      'paquete con 1 mundo': {'product_id': 'x2', 'type': 'non_consumable', 'kind': 'bundle', 'price_tier': 'family_bundle', 'world_ids': ['xochimilco'], 'store_ids': {'google': 'x2'}},
      'vende mundo gratuito': {'product_id': 'x3', 'type': 'non_consumable', 'kind': 'world', 'price_tier': 'single', 'world_ids': ['magical_village'], 'store_ids': {'google': 'x3'}},
      'product_id = world_id': {'product_id': 'xochimilco', 'type': 'non_consumable', 'kind': 'world', 'price_tier': 'single', 'world_ids': ['xochimilco'], 'store_ids': {'google': 'x4'}},
      'id de tienda duplicado': {'product_id': 'x5', 'type': 'non_consumable', 'kind': 'world', 'price_tier': 'single', 'world_ids': ['xochimilco'], 'store_ids': {'google': 'world_xochimilco'}},
      'mundo repetido': {'product_id': 'x6', 'type': 'non_consumable', 'kind': 'bundle', 'price_tier': 'family_bundle', 'world_ids': ['xochimilco', 'xochimilco'], 'store_ids': {'google': 'x6'}},
      'nivel de precio desconocido': {'product_id': 'x7', 'type': 'non_consumable', 'kind': 'world', 'price_tier': 'gratis_hoy', 'world_ids': ['xochimilco'], 'store_ids': {'google': 'x7'}},
    };
    for (final e in bad.entries) {
      test('rechaza producto inválido: ${e.key}', () {
        expect(() => ProductCatalog.fromJson(withProduct(e.value)), throwsA(isA<CatalogError>()));
      });
    }

    test('incorporar un mundo nuevo es solo dato: sin cambios de código', () {
      final j = releasedJson();
      (j['worlds'] as List).add({
        'world_id': 'baja_whales', 'title': {'es': 'Ballenas de Baja', 'en': 'Baja Whales'}, 'tier': 'premium', 'status': 'released',
        'planned_activities': 12, 'approvals': {'cultural': 'approved', 'pedagogical': 'approved'},
      });
      (j['products'] as List).add({'product_id': 'world_baja_whales', 'type': 'non_consumable', 'kind': 'world', 'price_tier': 'single',
        'world_ids': ['baja_whales'], 'store_ids': {'google': 'world_baja_whales'}, 'status': 'active'});
      final c = ProductCatalog.fromJson(j);
      expect(c.availability('world_baja_whales'), ProductAvailability.available);
      final ents = resolveEntitlements(c, [StoreTransaction(transactionId: 't', productId: 'world_baja_whales', state: TxState.purchased, purchasedAt: t0, verified: true)]);
      expect(ents.owns('baja_whales'), isTrue);
    });

    test('disponibilidad exige contenido lanzado Y aprobaciones', () {
      final j = releasedJson();
      final w = (j['worlds'] as List).cast<Map<String, dynamic>>().firstWhere((w) => w['world_id'] == 'little_market');
      w['approvals'] = {'cultural': 'pending', 'pedagogical': 'approved'};
      final c = ProductCatalog.fromJson(j);
      expect(c.availability('world_mexican_kitchen'), ProductAvailability.available);
      expect(c.availability('world_little_market'), ProductAvailability.comingSoon);
      expect(c.availability('bundle_first_adventures'), ProductAvailability.comingSoon, reason: 'un paquete no se vende si falta uno de sus mundos');
    });
  });

  group('Compras (MockPurchaseProvider + PurchaseService)', () {
    test('compra de mundo individual otorga solo ese mundo', () async {
      final (svc, _, _) = await setup(released());
      final out = await svc.buy('world_mexican_kitchen', approval: ok);
      expect(out.status, PurchaseStatus.success);
      expect(svc.canAccess('mexican_kitchen'), isTrue);
      expect(svc.canAccess('xochimilco'), isFalse);
      expect(svc.canAccess('magical_village'), isTrue, reason: 'el mundo gratuito siempre es accesible');
    });

    test('compra de paquete otorga todos sus mundos', () async {
      final (svc, _, _) = await setup(released());
      expect((await svc.buy('bundle_family_traditions', approval: ok)).status, PurchaseStatus.success);
      expect(svc.entitlements.ownedWorlds, {'mexican_kitchen', 'grandparents_games', 'magical_posadas'});
    });

    test('sin autorización parental (o caducada) no se compra', () async {
      final (svc, _, _) = await setup(released());
      expect((await svc.buy('world_xochimilco', approval: null)).status, PurchaseStatus.notAuthorized);
      final old = ParentalApproval(t0.subtract(const Duration(minutes: 6)));
      expect((await svc.buy('world_xochimilco', approval: old)).status, PurchaseStatus.notAuthorized);
      expect(svc.entitlements.ownedWorlds, isEmpty);
    });

    test('ejemplo del brief: tiene La cocina → el paquete muestra lo nuevo y exige confirmación', () async {
      final (svc, _, _) = await setup(released());
      await svc.buy('world_mexican_kitchen', approval: ok);
      final a = advise(svc.catalog, svc.entitlements, 'bundle_first_adventures');
      expect(a.alreadyOwned, ['mexican_kitchen']);
      expect(a.newWorlds, ['little_market', 'first_spanish_words']);
      expect(a.label, OwnershipLabel.partiallyOwned);
      expect(a.requiresOverlapConfirmation, isTrue);
      final first = await svc.buy('bundle_first_adventures', approval: ok);
      expect(first.status, PurchaseStatus.needsConfirmation);
      expect(first.message, contains('mexican_kitchen'));
      // Comprar los 2 nuevos por separado (2 × 4.99 = 9.98) es más barato que 12.99 → recomendación.
      expect(a.singlesTotal, 9.98);
      expect(a.recommendation, Recommendation.buySinglesInstead);
      final confirmed = await svc.buy('bundle_first_adventures', approval: ok, confirmedOverlap: true);
      expect(confirmed.status, PurchaseStatus.success);
      expect(svc.entitlements.ownedWorlds, {'mexican_kitchen', 'little_market', 'first_spanish_words'});
    });

    test('sin propiedad previa, un paquete conviene y se recomienda comprar', () async {
      final (svc, _, _) = await setup(released());
      final a = advise(svc.catalog, svc.entitlements, 'bundle_first_adventures');
      expect(a.singlesTotal, 14.97);
      expect(a.recommendation, Recommendation.buy);
      expect(a.requiresOverlapConfirmation, isFalse);
    });

    test('no se sugieren productos que no aportan contenido nuevo', () async {
      final (svc, _, _) = await setup(released());
      await svc.buy('bundle_spanish_explorer', approval: ok);
      final ids = suggestions(svc.catalog, svc.entitlements).map((a) => a.product.productId).toSet();
      expect(ids, isNot(contains('bundle_spanish_explorer')));
      expect(ids, isNot(contains('world_first_spanish_words')));
      expect(ids, isNot(contains('world_little_market')));
      expect(ids, contains('world_xochimilco'));
      expect((await svc.buy('world_little_market', approval: ok)).status, PurchaseStatus.alreadyOwned);
    });

    test('hoy, con el catálogo real, no hay nada que sugerir ni comprar', () async {
      final (svc, _, _) = await setup(ProductCatalog.fromJson(realJson()));
      expect(suggestions(svc.catalog, svc.entitlements), isEmpty);
      expect((await svc.buy('world_mexican_kitchen', approval: ok)).status, PurchaseStatus.notAvailable);
    });

    test('producto no devuelto por la tienda → no disponible, sin transacción', () async {
      final (svc, p, _) = await setup(released(), unavailable: {'world_xochimilco'});
      expect((await svc.buy('world_xochimilco', approval: ok)).status, PurchaseStatus.notAvailable);
      expect(await p.restore(), isEmpty);
      final prods = await p.fetchProducts({'world_xochimilco', 'world_mexican_kitchen'});
      expect(prods.map((e) => e.productId), ['world_mexican_kitchen']);
    });

    test('precios localizados por moneda (simulados) desde el catálogo', () async {
      final c = released();
      final usd = await MockPurchaseProvider(c).fetchProducts({'world_mexican_kitchen'});
      final mxn = await MockPurchaseProvider(c, currency: 'MXN').fetchProducts({'bundle_family_traditions'});
      expect(usd.single.localizedPrice, startsWith(r'US$4.99'));
      expect(mxn.single.localizedPrice, startsWith(r'MX$229.00'));
      expect(mxn.single.currencyCode, 'MXN');
    });

    test('cancelación y error no otorgan nada', () async {
      final (svc, p, _) = await setup(released());
      p.nextStatus = PurchaseStatus.cancelled;
      expect((await svc.buy('world_xochimilco', approval: ok)).status, PurchaseStatus.cancelled);
      p.nextStatus = PurchaseStatus.error;
      expect((await svc.buy('world_xochimilco', approval: ok)).status, PurchaseStatus.error);
      expect(svc.entitlements.ownedWorlds, isEmpty);
    });

    test('compra pendiente: sin acceso hasta que la tienda la completa', () async {
      final (svc, p, _) = await setup(released());
      p.nextStatus = PurchaseStatus.pending;
      final out = await svc.buy('world_xochimilco', approval: ok);
      expect(out.status, PurchaseStatus.pending);
      expect(svc.canAccess('xochimilco'), isFalse);
      p.completePending(out.transaction!.transactionId);
      await flush();
      expect(svc.canAccess('xochimilco'), isTrue);
    });

    test('reembolso retira el acceso del mundo', () async {
      final (svc, p, _) = await setup(released());
      final tx = (await svc.buy('world_xochimilco', approval: ok)).transaction!;
      p.refund(tx.transactionId);
      await flush();
      expect(svc.canAccess('xochimilco'), isFalse);
    });

    test('reembolso del individual NO quita un mundo que también cubre un paquete', () async {
      final (svc, p, _) = await setup(released());
      final single = (await svc.buy('world_mexican_kitchen', approval: ok)).transaction!;
      await svc.buy('bundle_family_traditions', approval: ok, confirmedOverlap: true);
      p.refund(single.transactionId);
      await flush();
      expect(svc.canAccess('mexican_kitchen'), isTrue);
    });

    test('revocación (p. ej. Family Sharing retirado) quita el acceso del paquete completo', () async {
      final (svc, p, _) = await setup(released());
      final tx = (await svc.buy('bundle_spanish_explorer', approval: ok)).transaction!;
      p.revoke(tx.transactionId);
      await flush();
      expect(svc.entitlements.ownedWorlds, isEmpty);
    });

    test('transacciones duplicadas se cuentan una vez', () async {
      final (svc, p, s) = await setup(released());
      final tx = (await svc.buy('world_xochimilco', approval: ok)).transaction!;
      p.redeliver(tx.transactionId);
      p.redeliver(tx.transactionId);
      await flush();
      expect(await s.transactions(), hasLength(1));
      expect(svc.entitlements.sources['xochimilco'], {tx.transactionId});
      // Restaurar con id original igual tampoco duplica.
      final dup = StoreTransaction(transactionId: 'restore_99', originalTransactionId: tx.transactionId, productId: 'world_xochimilco', state: TxState.purchased, purchasedAt: t0, verified: true);
      expect(resolveEntitlements(svc.catalog, [tx, dup, dup]).sources['xochimilco'], hasLength(1));
    });

    test('transacción no verificada no otorga acceso', () {
      final c = released();
      final e = resolveEntitlements(c, [StoreTransaction(transactionId: 'x', productId: 'world_xochimilco', state: TxState.purchased, purchasedAt: t0)]);
      expect(e.ownedWorlds, isEmpty);
    });
  });

  group('Restauración, persistencia y offline', () {
    test('restaurar en un dispositivo nuevo recupera mundos individuales y paquetes', () async {
      final c = released();
      final (svc, provider, _) = await setup(c);
      await svc.buy('world_xochimilco', approval: ok);
      await svc.buy('bundle_spanish_explorer', approval: ok);
      // Nuevo dispositivo: almacén vacío, misma cuenta de tienda.
      final fresh = PurchaseService(catalog: c, provider: provider, store: InMemoryPurchaseStore(), clock: () => t0);
      await fresh.start();
      expect(fresh.entitlements.ownedWorlds, isEmpty);
      final r = await fresh.restore();
      expect(r.newlyRestored, {'xochimilco', 'first_spanish_words', 'little_market'});
      expect((await fresh.restore()).newlyRestored, isEmpty, reason: 'restaurar dos veces es idempotente');
    });

    test('restauración no revive compras reembolsadas', () async {
      final c = released();
      final (svc, provider, _) = await setup(c);
      final tx = (await svc.buy('world_xochimilco', approval: ok)).transaction!;
      provider.refund(tx.transactionId);
      final fresh = PurchaseService(catalog: c, provider: provider, store: InMemoryPurchaseStore(), clock: () => t0);
      await fresh.start();
      expect((await fresh.restore()).restoredWorlds, isEmpty);
    });

    test('acceso offline: al reiniciar sin red se usa el snapshot persistido', () async {
      final c = released();
      final (svc, _, store) = await setup(c);
      await svc.buy('bundle_family_traditions', approval: ok);
      // Reinicio con proveedor "sin red" (no restaura) pero mismo almacén local.
      final offline = PurchaseService(catalog: c, provider: MockPurchaseProvider(c), store: store, clock: () => t0);
      await offline.start();
      expect(offline.canAccess('magical_posadas'), isTrue);
      expect(offline.canAccess('xochimilco'), isFalse);
    });

    test('snapshot de entitlements: ida y vuelta JSON', () {
      final e = Entitlements(sources: {'xochimilco': {'a', 'b'}}, catalogVersion: '2.0.0');
      final back = Entitlements.fromJson(jsonDecode(jsonEncode(e.toJson())) as Map<String, Object?>);
      expect(back.sources, e.sources);
      expect(back.catalogVersion, '2.0.0');
    });

    test('compatibilidad: un producto RETIRADO sigue otorgando acceso, pero no se vende', () {
      final j = releasedJson();
      (j['products'] as List).cast<Map<String, dynamic>>().firstWhere((p) => p['product_id'] == 'bundle_spanish_explorer')['status'] = 'retired';
      final c = ProductCatalog.fromJson(j);
      expect(c.availability('bundle_spanish_explorer'), ProductAvailability.retired);
      final e = resolveEntitlements(c, [StoreTransaction(transactionId: 'old', productId: 'bundle_spanish_explorer', state: TxState.purchased, purchasedAt: t0, verified: true)]);
      expect(e.ownedWorlds, {'first_spanish_words', 'little_market'});
      expect(advise(c, Entitlements.empty, 'bundle_spanish_explorer').canBuy, isFalse);
    });

    test('producto desconocido y suscripciones: sin acceso y reportados como anomalía', () {
      final c = released();
      final e = resolveEntitlements(c, [
        StoreTransaction(transactionId: 'u', productId: 'world_atlantis', state: TxState.purchased, purchasedAt: t0, verified: true),
      ]);
      expect(e.ownedWorlds, isEmpty);
      expect(e.anomalies.single, contains('world_atlantis'));
    });
  });
}
