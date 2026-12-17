import 'dart:async';

import 'entitlements.dart';

class ProductInfo {
  const ProductInfo({required this.id, required this.title, required this.localizedPrice, required this.kind, this.isSandbox = false});
  final String id, title;

  /// Precio localizado TAL COMO lo devuelve la tienda (moneda y formato incluidos).
  final String localizedPrice;
  final ProductKind kind;
  final bool isSandbox;
}

enum PurchaseStatus { success, pending, cancelled, alreadyOwned, error }

class PurchaseOutcome {
  const PurchaseOutcome(this.status, {this.transaction, this.message});
  final PurchaseStatus status;
  final StoreTransaction? transaction;
  final String? message;
}

/// Abstracción de tienda. Implementaciones previstas:
/// - MockPurchaseProvider (desarrollo/pruebas, este archivo).
/// - PlayBillingProvider vía `in_app_purchase` o RevenueCat (Fase 4, ver docs/MONETIZATION.md).
abstract interface class PurchaseProvider {
  bool get isSandbox;
  Future<List<ProductInfo>> products();
  Future<PurchaseOutcome> buy(String productId);
  Future<List<StoreTransaction>> restore();
}

/// Proveedor simulado. NUNCA cobra. Precios marcados como simulados.
class MockPurchaseProvider implements PurchaseProvider {
  MockPurchaseProvider({DateTime Function()? clock, this.nextStatus = PurchaseStatus.success}) : _clock = clock ?? DateTime.now;

  final DateTime Function() _clock;
  PurchaseStatus nextStatus;
  final List<StoreTransaction> _ledger = [];
  int _seq = 0;

  @override
  bool get isSandbox => true;

  @override
  Future<List<ProductInfo>> products() async => const [
        ProductInfo(id: Products.worldMexicanKitchen, title: 'Mi cocinita mexicana', localizedPrice: r'MX$89.00 (simulado)', kind: ProductKind.nonConsumable, isSandbox: true),
        ProductInfo(id: Products.passportMonthly, title: 'Pasaporte Mágico mensual', localizedPrice: r'MX$129.00/mes (simulado)', kind: ProductKind.subscription, isSandbox: true),
        ProductInfo(id: Products.passportAnnual, title: 'Pasaporte Mágico anual', localizedPrice: r'MX$899.00/año (simulado)', kind: ProductKind.subscription, isSandbox: true),
      ];

  @override
  Future<PurchaseOutcome> buy(String productId) async {
    final now = _clock();
    final already = resolveEntitlements(_ledger);
    final world = Products.worldForProduct[productId];
    if (world != null && already.ownedWorlds.contains(world)) return const PurchaseOutcome(PurchaseStatus.alreadyOwned);
    if (Products.kindOf(productId) == ProductKind.subscription && already.subscriptionActive(now)) {
      return const PurchaseOutcome(PurchaseStatus.alreadyOwned);
    }
    switch (nextStatus) {
      case PurchaseStatus.cancelled:
        return const PurchaseOutcome(PurchaseStatus.cancelled);
      case PurchaseStatus.error:
        return const PurchaseOutcome(PurchaseStatus.error, message: 'Error simulado de tienda');
      case PurchaseStatus.pending:
        final t = StoreTransaction(transactionId: 'mock_${++_seq}', productId: productId, state: TxState.pending, purchasedAt: now, verified: true);
        _ledger.add(t);
        return PurchaseOutcome(PurchaseStatus.pending, transaction: t);
      case PurchaseStatus.success || PurchaseStatus.alreadyOwned:
        final expires = switch (productId) {
          Products.passportMonthly => now.add(const Duration(days: 30)),
          Products.passportAnnual => now.add(const Duration(days: 365)),
          _ => null,
        };
        final t = StoreTransaction(transactionId: 'mock_${++_seq}', productId: productId, state: TxState.purchased, purchasedAt: now, expiresAt: expires, verified: true);
        _ledger.add(t);
        return PurchaseOutcome(PurchaseStatus.success, transaction: t);
    }
  }

  /// Simula reembolso emitido por la tienda.
  void refund(String transactionId) {
    final i = _ledger.indexWhere((t) => t.transactionId == transactionId);
    final t = _ledger[i];
    _ledger[i] = StoreTransaction(transactionId: t.transactionId, productId: t.productId, state: TxState.refunded, purchasedAt: t.purchasedAt, expiresAt: t.expiresAt, verified: t.verified);
  }

  @override
  Future<List<StoreTransaction>> restore() async => List.unmodifiable(_ledger);
}
