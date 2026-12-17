/// Proveedor SIMULADO para desarrollo y pruebas. NUNCA cobra.
library;

import 'dart:async';

import 'catalog.dart';
import 'purchase_provider.dart';
import 'transactions.dart';

class MockPurchaseProvider implements PurchaseProvider {
  MockPurchaseProvider(this.catalog, {this.currency = 'USD', DateTime Function()? clock, this.unavailableInStore = const {}})
      : _clock = clock ?? DateTime.now;

  final ProductCatalog catalog;
  final String currency;
  final DateTime Function() _clock;

  /// Productos que la "tienda" no devuelve (p. ej. no configurados en la consola).
  final Set<String> unavailableInStore;

  /// Resultado forzado de la siguiente compra (para probar errores, cancelaciones y pendientes).
  PurchaseStatus nextStatus = PurchaseStatus.success;

  final List<StoreTransaction> _ledger = [];
  final _updates = StreamController<StoreTransaction>.broadcast();
  int _seq = 0;

  @override
  bool get isSandbox => true;

  @override
  Stream<StoreTransaction> get updates => _updates.stream;

  @override
  Future<List<StoreProduct>> fetchProducts(Set<String> productIds) async => [
        for (final id in productIds)
          if (!unavailableInStore.contains(id) && catalog.referencePrice(id, currency) != null)
            StoreProduct(
              productId: id,
              rawPrice: catalog.referencePrice(id, currency)!,
              currencyCode: currency,
              localizedPrice: '${currency == 'MXN' ? r'MX$' : r'US$'}${catalog.referencePrice(id, currency)!.toStringAsFixed(2)} (simulado)',
            ),
      ];

  @override
  Future<PurchaseOutcome> buy(String productId) async {
    if (unavailableInStore.contains(productId) || !catalog.products.containsKey(productId)) {
      return const PurchaseOutcome(PurchaseStatus.notAvailable);
    }
    // La tienda real rechaza recomprar un no consumible activo del MISMO producto.
    final owned = _ledger.any((t) => t.productId == productId && t.state == TxState.purchased);
    if (owned) return const PurchaseOutcome(PurchaseStatus.alreadyOwned);
    switch (nextStatus) {
      case PurchaseStatus.cancelled:
        return const PurchaseOutcome(PurchaseStatus.cancelled);
      case PurchaseStatus.error:
        return const PurchaseOutcome(PurchaseStatus.error, message: 'Error simulado de tienda');
      case PurchaseStatus.pending:
        final t = _tx(productId, TxState.pending);
        return PurchaseOutcome(PurchaseStatus.pending, transaction: t);
      default:
        final t = _tx(productId, TxState.purchased);
        return PurchaseOutcome(PurchaseStatus.success, transaction: t);
    }
  }

  StoreTransaction _tx(String productId, TxState state) {
    final t = StoreTransaction(transactionId: 'mock_${++_seq}', productId: productId, state: state, purchasedAt: _clock(), verified: true);
    _ledger.add(t);
    return t;
  }

  void _set(String txId, TxState state) {
    final i = _ledger.indexWhere((t) => t.transactionId == txId);
    _ledger[i] = _ledger[i].copyWith(state: state);
    _updates.add(_ledger[i]);
  }

  /// Simula que un pago pendiente se completa (p. ej. aprobación de pago diferido).
  void completePending(String txId) => _set(txId, TxState.purchased);

  /// Simula un reembolso emitido por la tienda.
  void refund(String txId) => _set(txId, TxState.refunded);

  /// Simula una revocación (p. ej. Family Sharing retirado o contracargo).
  void revoke(String txId) => _set(txId, TxState.revoked);

  /// Simula que la tienda reentrega la misma transacción (ocurre en la práctica).
  void redeliver(String txId) => _updates.add(_ledger.firstWhere((t) => t.transactionId == txId));

  @override
  Future<List<StoreTransaction>> restore() async => List.unmodifiable(_ledger);

  Future<void> dispose() => _updates.close();
}
