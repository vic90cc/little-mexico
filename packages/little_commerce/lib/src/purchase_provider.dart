/// Abstracción de tienda (PurchaseProvider). Reutiliza el contrato del prototipo y lo amplía.
/// Implementaciones previstas (Fase 3–4, NO en este paquete):
/// - StoreKit 2 (iOS) y Google Play Billing (PBL 8) vía `in_app_purchase`.
/// - RevenueCat solo si la evaluación de docs/MONETIZATION.md §6 lo justifica.
library;

import 'transactions.dart';

/// Producto tal como lo devuelve la tienda: precio LOCALIZADO, nunca calculado por la app.
class StoreProduct {
  const StoreProduct({required this.productId, required this.localizedPrice, required this.rawPrice, required this.currencyCode});
  final String productId;
  final String localizedPrice;
  final double rawPrice;
  final String currencyCode;
}

enum PurchaseStatus { success, pending, cancelled, alreadyOwned, notAvailable, notAuthorized, needsConfirmation, error }

class PurchaseOutcome {
  const PurchaseOutcome(this.status, {this.transaction, this.message});
  final PurchaseStatus status;
  final StoreTransaction? transaction;
  final String? message;
}

abstract interface class PurchaseProvider {
  bool get isSandbox;

  /// Consulta precios localizados. Productos que la tienda no devuelve quedan fuera.
  Future<List<StoreProduct>> fetchProducts(Set<String> productIds);

  Future<PurchaseOutcome> buy(String productId);

  /// Devuelve TODAS las transacciones conocidas por la tienda para esta cuenta.
  Future<List<StoreTransaction>> restore();

  /// Actualizaciones asíncronas (pendiente → comprado, reembolsos, revocaciones).
  Stream<StoreTransaction> get updates;
}
