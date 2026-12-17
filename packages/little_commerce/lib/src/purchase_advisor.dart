/// Asesor de compra para la tienda parental: detecta contenido ya adquirido en paquetes.
///
/// Las tiendas (App Store / Google Play) NO ofrecen precios dinámicos por propiedad previa
/// para compras dentro de la app (ver docs/MONETIZATION.md §4). Por eso los paquetes tienen
/// precio fijo y la app:
/// - oculta como sugerencia cualquier producto que no aporte mundos nuevos;
/// - muestra qué mundos son nuevos y cuáles ya tiene la familia;
/// - pide confirmación explícita si hay solapamiento;
/// - recomienda comprar individuales si sale más barato.
library;

import 'catalog.dart';
import 'entitlements.dart';

enum OwnershipLabel { available, owned, partiallyOwned, comingSoon, retired }

enum Recommendation { buy, buySinglesInstead, alreadyOwned, notAvailable }

class PurchaseAdvice {
  const PurchaseAdvice({
    required this.product,
    required this.label,
    required this.newWorlds,
    required this.alreadyOwned,
    required this.recommendation,
    required this.price,
    this.singlesTotal,
  });

  final DigitalProduct product;
  final OwnershipLabel label;
  final List<String> newWorlds;
  final List<String> alreadyOwned;
  final Recommendation recommendation;

  /// Precio del producto en la moneda consultada (de la tienda si se proporcionó).
  final double? price;

  /// Costo de comprar SOLO los mundos nuevos por separado (si todos tienen producto individual).
  final double? singlesTotal;

  bool get requiresOverlapConfirmation => alreadyOwned.isNotEmpty && newWorlds.isNotEmpty;
  bool get canBuy => recommendation == Recommendation.buy || recommendation == Recommendation.buySinglesInstead;
  double? get pricePerNewWorld => (price == null || newWorlds.isEmpty) ? null : price! / newWorlds.length;
}

/// [prices]: precios por productId en la moneda local. Si se omite, se usan precios de referencia.
PurchaseAdvice advise(
  ProductCatalog catalog,
  Entitlements ents,
  String productId, {
  String currency = 'USD',
  Map<String, double>? prices,
}) {
  final p = catalog.products[productId] ?? (throw CatalogError('producto desconocido: $productId'));
  double? priceOf(String id) => prices != null ? prices[id] : catalog.referencePrice(id, currency);
  final owned = [for (final w in p.worldIds) if (ents.owns(w)) w];
  final fresh = [for (final w in p.worldIds) if (!ents.owns(w)) w];
  final availability = catalog.availability(productId);

  double? singles;
  if (fresh.isNotEmpty) {
    var sum = 0.0;
    for (final w in fresh) {
      final s = catalog.singleFor(w);
      final sp = s == null || catalog.availability(s.productId) != ProductAvailability.available ? null : priceOf(s.productId);
      if (sp == null) {
        sum = double.nan;
        break;
      }
      sum += sp;
    }
    singles = sum.isNaN ? null : double.parse(sum.toStringAsFixed(2));
  }
  final price = priceOf(productId);

  final OwnershipLabel label;
  final Recommendation rec;
  if (fresh.isEmpty) {
    label = OwnershipLabel.owned;
    rec = Recommendation.alreadyOwned;
  } else if (availability == ProductAvailability.retired) {
    label = OwnershipLabel.retired;
    rec = Recommendation.notAvailable;
  } else if (availability != ProductAvailability.available) {
    label = OwnershipLabel.comingSoon;
    rec = Recommendation.notAvailable;
  } else {
    label = owned.isEmpty ? OwnershipLabel.available : OwnershipLabel.partiallyOwned;
    rec = (p.isBundle && singles != null && price != null && singles <= price)
        ? Recommendation.buySinglesInstead
        : Recommendation.buy;
  }
  return PurchaseAdvice(
    product: p,
    label: label,
    newWorlds: fresh,
    alreadyOwned: owned,
    recommendation: rec,
    price: price,
    singlesTotal: singles,
  );
}

/// Productos a SUGERIR en la tienda parental: solo los que aportan contenido nuevo y se pueden comprar.
List<PurchaseAdvice> suggestions(ProductCatalog catalog, Entitlements ents, {String currency = 'USD', Map<String, double>? prices}) => [
      for (final id in catalog.products.keys)
        if (catalog.products[id]!.kind != ProductKind.subscription)
          advise(catalog, ents, id, currency: currency, prices: prices),
    ].where((a) => a.canBuy).toList();
