import 'dart:convert';

import 'package:flutter/services.dart';

import '../models/content_models.dart';

/// Carga el catálogo de contenido empaquetado (offline). Índice: content/index.json.
class ContentLoader {
  ContentLoader({AssetBundle? bundle}) : bundle = bundle ?? rootBundle;
  final AssetBundle bundle;

  Future<Map<String, dynamic>> _json(String path) async => jsonDecode(await bundle.loadString(path)) as Map<String, dynamic>;

  Future<ContentCatalog> load() async {
    final index = await _json('content/index.json');
    final worlds = <WorldManifest>[];
    final activities = <String, ActivityConfig>{};
    for (final w in index['worlds'] as List) {
      final dir = 'content/worlds/$w';
      final manifest = WorldManifest.fromJson(await _json('$dir/world.json'));
      worlds.add(manifest);
      for (final a in manifest.activityIds) {
        activities[a] = ActivityConfig.fromJson(await _json('$dir/activities/$a.json'));
      }
    }
    return ContentCatalog(worlds, activities);
  }
}
