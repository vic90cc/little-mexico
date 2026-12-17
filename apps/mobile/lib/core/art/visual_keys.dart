/// Validación pura (sin Flutter) de claves visuales. Ver VisualRegistry.
abstract final class VisualKeys {
  static const vectorIds = {'milo', 'house', 'balloon', 'pot', 'casita'};
  static const gameColorKeys = {'pink', 'turquoise', 'yellow', 'green', 'blue', 'purple'};

  static bool exists(String key, {Set<String> bundledAssets = const {}}) {
    final parts = key.split(':');
    if (parts.first == 'vector') {
      if (parts.length < 2 || !vectorIds.contains(parts[1])) return false;
      if (parts.length == 3) return gameColorKeys.contains(parts[2]);
      return parts.length == 2;
    }
    if (parts.first == 'asset') return bundledAssets.contains(key.substring(6));
    return false;
  }
}
