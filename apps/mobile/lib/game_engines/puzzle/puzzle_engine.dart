import 'dart:math' as math;

import '../common/engine_contract.dart';

/// Engine 02 — Puzzle Engine. Rompecabezas en cuadrícula (2, 4, 6, 9 piezas) con
/// posicionamiento asistido: soltar cerca de la ranura correcta "imanta" la pieza.
class PuzzleSpec implements EngineSpec {
  const PuzzleSpec();
  @override
  String get engineId => 'puzzle';
  @override
  int get maxDifficulty => 4;

  static const allowedPieces = {2, 4, 6, 9};

  @override
  List<String> validateConfig(Map<String, dynamic> c) {
    final errors = <String>[];
    if (c['image'] is! String) errors.add('image requerido');
    final tol = c['snap_tolerance'];
    if (tol is! num || tol <= 0 || tol > 0.5) errors.add('snap_tolerance debe estar en (0, 0.5]');
    final levels = (c['levels'] as Map?) ?? const {};
    for (var l = 1; l <= maxDifficulty; l++) {
      final lv = levels['$l'];
      if (lv is! Map || lv['cols'] is! int || lv['rows'] is! int) {
        errors.add('nivel $l inválido');
        continue;
      }
      final n = (lv['cols'] as int) * (lv['rows'] as int);
      if (!allowedPieces.contains(n)) errors.add('nivel $l: $n piezas no soportadas');
    }
    return errors;
  }
}

class PuzzlePiece {
  PuzzlePiece(this.index, this.col, this.row);
  final int index;
  final int col;
  final int row;
  bool placed = false;
  String get id => 'piece_$index';
}

class PuzzleEngine {
  PuzzleEngine({required Map<String, dynamic> config, required int difficulty, required int seed}) {
    final errors = const PuzzleSpec().validateConfig(config);
    if (errors.isNotEmpty) throw EngineConfigError(errors.join('; '));
    level = clampLevel(difficulty, const PuzzleSpec().maxDifficulty);
    final lv = (config['levels'] as Map)['$level'] as Map;
    cols = lv['cols'] as int;
    rows = lv['rows'] as int;
    image = config['image'] as String;
    snapTolerance = (config['snap_tolerance'] as num).toDouble();
    showSilhouette = config['silhouette'] != false;
    final pieces = [for (var r = 0; r < rows; r++) for (var c = 0; c < cols; c++) PuzzlePiece(r * cols + c, c, r)];
    tray = seededShuffle(pieces, seed);
  }

  late final int level, cols, rows;
  late final String image;
  late final double snapTolerance;
  late final bool showSilhouette;

  /// Piezas en el orden en que aparecen en la bandeja.
  late final List<PuzzlePiece> tray;
  final log = AttemptLog();

  int get pieceCount => cols * rows;
  bool get isComplete => tray.every((p) => p.placed);
  PuzzlePiece piece(String id) => tray.firstWhere((p) => p.id == id);

  /// Centro normalizado (0..1) de la ranura de una pieza.
  (double, double) slotCenter(PuzzlePiece p) => ((p.col + 0.5) / cols, (p.row + 0.5) / rows);

  /// Soltar en una posición normalizada del tablero (0..1). Tolerancia relativa al tamaño de celda.
  EngineFeedback dropAt(String pieceId, double x, double y) {
    final p = piece(pieceId);
    final (cx, cy) = slotCenter(p);
    final dx = (x - cx) * cols, dy = (y - cy) * rows; // en unidades de celda
    final dist = math.sqrt(dx * dx + dy * dy);
    return _resolve(p, dist <= 0.5 + snapTolerance);
  }

  /// Alternativa sin arrastre: pieza seleccionada → toque en ranura.
  EngineFeedback dropOnSlot(String pieceId, int slotIndex) => _resolve(piece(pieceId), piece(pieceId).index == slotIndex);

  EngineFeedback _resolve(PuzzlePiece p, bool ok) {
    if (p.placed) return const EngineFeedback(FeedbackKind.correct);
    if (ok) {
      p.placed = true;
      log.correct();
      return isComplete ? const EngineFeedback(FeedbackKind.activityComplete) : EngineFeedback(FeedbackKind.correct, targetId: 'slot_${p.index}');
    }
    log.error();
    return log.shouldAutoHint ? hint(p.id) : const EngineFeedback(FeedbackKind.tryAgain);
  }

  EngineFeedback hint(String pieceId) {
    log.hint();
    return EngineFeedback(FeedbackKind.hint, targetId: 'slot_${piece(pieceId).index}');
  }
}
