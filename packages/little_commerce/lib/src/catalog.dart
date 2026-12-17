/// Catálogo de productos digitales de Little México (dato, no código).
///
/// Separación clave:
/// - `worldId`: identificador PERMANENTE del contenido (no cambia nunca).
/// - `productId`: identificador COMERCIAL; un producto desbloquea uno o varios mundos.
/// - `storeIds`: mapeo a los IDs de cada tienda (StoreProductMapping).
library;

enum WorldTier { free, premium }

/// Ciclo de vida del contenido. Solo `released` puede venderse.
enum WorldStatus { backlog, concept, prototype, inDevelopment, released, retired }

enum ApprovalState { pending, approved, rejected }

enum ProductKind { world, bundle, subscription }

enum ProductType { nonConsumable, subscription }

enum Store { apple, google, mock }

/// Estado de venta de un producto (ProductAvailability).
enum ProductAvailability {
  /// Se puede comprar: todo su contenido existe y está aprobado.
  available,

  /// Contenido aún no listo: se muestra «Próximamente» SIN botón de compra.
  comingSoon,

  /// Ya no se vende, pero las compras previas siguen otorgando acceso.
  retired,

  /// Tipo de producto deshabilitado en el MVP (p. ej. suscripción).
  disabled,
}

class World {
  const World({
    required this.worldId,
    required this.titles,
    required this.tier,
    required this.status,
    required this.plannedActivities,
    this.cultural = ApprovalState.pending,
    this.pedagogical = ApprovalState.pending,
  });

  final String worldId;
  final Map<String, String> titles;
  final WorldTier tier;
  final WorldStatus status;
  final int plannedActivities;
  final ApprovalState cultural, pedagogical;

  bool get isFree => tier == WorldTier.free;
  bool get sellable =>
      status == WorldStatus.released && cultural == ApprovalState.approved && pedagogical == ApprovalState.approved;

  String title(String lang) => titles[lang] ?? titles['es'] ?? worldId;
}

class DigitalProduct {
  const DigitalProduct({
    required this.productId,
    required this.kind,
    required this.type,
    required this.priceTier,
    required this.worldIds,
    required this.storeIds,
    this.retired = false,
    this.titles = const {},
  });

  final String productId;
  final ProductKind kind;
  final ProductType type;
  final String priceTier;
  final List<String> worldIds; // BundleItem: cada mundo incluido
  final Map<Store, String> storeIds;
  final bool retired;
  final Map<String, String> titles;

  bool get isBundle => kind == ProductKind.bundle;
}

class CatalogError implements Exception {
  CatalogError(this.message);
  final String message;
  @override
  String toString() => 'CatalogError: $message';
}

T _enum<T extends Enum>(List<T> values, String raw) {
  final norm = raw.replaceAll('_', '').toLowerCase();
  return values.firstWhere((v) => v.name.toLowerCase() == norm, orElse: () => throw CatalogError('valor desconocido: $raw'));
}

class ProductCatalog {
  ProductCatalog({
    required this.version,
    required List<World> worlds,
    required List<DigitalProduct> products,
    required this.referencePrices,
    this.subscriptionsEnabled = false,
  })  : worlds = {for (final w in worlds) w.worldId: w},
        products = {for (final p in products) p.productId: p} {
    _validate(worlds, products);
  }

  final String version;
  final Map<String, World> worlds;
  final Map<String, DigitalProduct> products;

  /// Precios de REFERENCIA por nivel y moneda (hipótesis). La app muestra los de la tienda.
  final Map<String, Map<String, double>> referencePrices;
  final bool subscriptionsEnabled;

  factory ProductCatalog.fromJson(Map<String, dynamic> j) {
    final worlds = [
      for (final w in (j['worlds'] as List).cast<Map<String, dynamic>>())
        World(
          worldId: w['world_id'] as String,
          titles: Map<String, String>.from(w['title'] as Map),
          tier: _enum(WorldTier.values, w['tier'] as String),
          status: _enum(WorldStatus.values, w['status'] as String),
          plannedActivities: (w['planned_activities'] as num).toInt(),
          cultural: _enum(ApprovalState.values, (w['approvals'] as Map)['cultural'] as String),
          pedagogical: _enum(ApprovalState.values, (w['approvals'] as Map)['pedagogical'] as String),
        ),
    ];
    final products = [
      for (final p in (j['products'] as List).cast<Map<String, dynamic>>())
        DigitalProduct(
          productId: p['product_id'] as String,
          kind: _enum(ProductKind.values, p['kind'] as String),
          type: _enum(ProductType.values, p['type'] as String),
          priceTier: p['price_tier'] as String,
          worldIds: List<String>.from(p['world_ids'] as List),
          storeIds: {
            for (final e in (p['store_ids'] as Map).entries) _enum(Store.values, e.key as String): e.value as String,
          },
          retired: p['status'] == 'retired',
          titles: p['title'] == null ? const {} : Map<String, String>.from(p['title'] as Map),
        ),
    ];
    final prices = <String, Map<String, double>>{
      for (final e in (j['price_tiers'] as Map).entries)
        e.key as String: {for (final c in (e.value as Map).entries) c.key as String: (c.value as num).toDouble()},
    };
    return ProductCatalog(
      version: j['catalog_version'] as String,
      worlds: worlds,
      products: products,
      referencePrices: prices,
      subscriptionsEnabled: (j['rules'] as Map?)?['subscriptions_enabled'] == true,
    );
  }

  void _validate(List<World> ws, List<DigitalProduct> ps) {
    if (worlds.length != ws.length) throw CatalogError('world_id duplicado');
    if (products.length != ps.length) throw CatalogError('product_id duplicado');
    final storeSeen = <String>{};
    for (final p in ps) {
      if (worlds.containsKey(p.productId)) throw CatalogError('product_id igual a un world_id: ${p.productId}');
      if (!referencePrices.containsKey(p.priceTier) && p.kind != ProductKind.subscription) {
        throw CatalogError('nivel de precio desconocido: ${p.priceTier}');
      }
      if (p.worldIds.isEmpty) throw CatalogError('${p.productId} no incluye mundos');
      if (p.worldIds.toSet().length != p.worldIds.length) throw CatalogError('${p.productId} repite mundos');
      for (final w in p.worldIds) {
        final world = worlds[w];
        if (world == null) throw CatalogError('${p.productId} referencia mundo inexistente: $w');
        if (world.isFree) throw CatalogError('${p.productId} vende un mundo gratuito: $w');
      }
      if (p.kind == ProductKind.world && p.worldIds.length != 1) throw CatalogError('${p.productId}: un mundo individual debe tener 1 mundo');
      if (p.kind == ProductKind.bundle && p.worldIds.length < 2) throw CatalogError('${p.productId}: un paquete necesita ≥2 mundos');
      if (p.kind != ProductKind.subscription && p.type != ProductType.nonConsumable) {
        throw CatalogError('${p.productId}: mundos y paquetes deben ser no consumibles');
      }
      for (final e in p.storeIds.entries) {
        if (!storeSeen.add('${e.key.name}:${e.value}')) throw CatalogError('store id duplicado: ${e.value}');
      }
    }
  }

  World world(String id) => worlds[id] ?? (throw CatalogError('mundo desconocido: $id'));

  /// Producto individual que vende exactamente un mundo (si existe y no está retirado).
  DigitalProduct? singleFor(String worldId) {
    for (final p in products.values) {
      if (p.kind == ProductKind.world && !p.retired && p.worldIds.single == worldId) return p;
    }
    return null;
  }

  /// StoreProductMapping inverso: id de tienda → producto del catálogo.
  DigitalProduct? byStoreId(Store store, String storeProductId) {
    for (final p in products.values) {
      if (p.storeIds[store] == storeProductId) return p;
    }
    return null;
  }

  ProductAvailability availability(String productId) {
    final p = products[productId] ?? (throw CatalogError('producto desconocido: $productId'));
    if (p.kind == ProductKind.subscription && !subscriptionsEnabled) return ProductAvailability.disabled;
    if (p.retired) return ProductAvailability.retired;
    return p.worldIds.every((w) => world(w).sellable) ? ProductAvailability.available : ProductAvailability.comingSoon;
  }

  double? referencePrice(String productId, String currency) => referencePrices[products[productId]?.priceTier]?[currency];
}
