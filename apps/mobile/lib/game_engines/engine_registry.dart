import 'classification/classification_engine.dart';
import 'common/engine_contract.dart';
import 'counting/counting_engine.dart';
import 'puzzle/puzzle_engine.dart';

/// Motores disponibles. memory y sequence están planificados (BACKLOG) y su ausencia
/// hace fallar la validación de cualquier actividad que los use.
const Map<String, EngineSpec> engineSpecs = {
  'classification': ClassificationSpec(),
  'puzzle': PuzzleSpec(),
  'counting': CountingSpec(),
};
