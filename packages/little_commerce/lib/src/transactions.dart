/// Transacciones de compra (PurchaseTransaction). Portado y generalizado de
/// apps/mobile/lib/integrations/purchases/entitlements.dart (prototipo pausado).
library;

enum TxState { purchased, pending, refunded, revoked }

class StoreTransaction {
  const StoreTransaction({
    required this.transactionId,
    required this.productId,
    required this.state,
    required this.purchasedAt,
    this.verified = false,
    this.originalTransactionId,
  });

  /// ID único de la tienda. Clave de deduplicación.
  final String transactionId;

  /// ID del CATÁLOGO (ya traducido desde el id de tienda con StoreProductMapping).
  final String productId;
  final TxState state;
  final DateTime purchasedAt;

  /// Validación de la transacción (StoreKit 2 verificado / token de Play reconocido).
  final bool verified;

  /// En restauraciones la tienda puede reportar el id original.
  final String? originalTransactionId;

  String get dedupeKey => originalTransactionId ?? transactionId;

  StoreTransaction copyWith({TxState? state, bool? verified}) => StoreTransaction(
        transactionId: transactionId,
        productId: productId,
        state: state ?? this.state,
        purchasedAt: purchasedAt,
        verified: verified ?? this.verified,
        originalTransactionId: originalTransactionId,
      );

  Map<String, Object?> toJson() => {
        'transaction_id': transactionId,
        'product_id': productId,
        'state': state.name,
        'purchased_at': purchasedAt.toIso8601String(),
        'verified': verified,
        'original_transaction_id': originalTransactionId,
      };

  static StoreTransaction fromJson(Map<String, Object?> j) => StoreTransaction(
        transactionId: j['transaction_id'] as String,
        productId: j['product_id'] as String,
        state: TxState.values.byName(j['state'] as String),
        purchasedAt: DateTime.parse(j['purchased_at'] as String),
        verified: j['verified'] == true,
        originalTransactionId: j['original_transaction_id'] as String?,
      );
}
