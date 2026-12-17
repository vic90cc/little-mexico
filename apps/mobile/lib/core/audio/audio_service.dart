import 'package:audioplayers/audioplayers.dart';

/// Efectos disponibles (generados por tools/audio_pipeline/generate_sfx.py).
enum Sfx { tap, placeOk, tryAgain, complete, stamp }

/// Servicio de audio con volúmenes independientes. Sin red: sólo recursos empaquetados.
abstract interface class AudioService {
  Future<void> play(Sfx sfx);

  /// Reproduce una narración si tiene audio; si no, no hace nada (la UI muestra subtítulo).
  Future<void> narrate(String? audioAsset);
  void configure({required bool enabled, required double sfxVolume, required double musicVolume});
  Future<void> stopAll();
}

class NoopAudioService implements AudioService {
  final played = <Sfx>[];
  @override
  Future<void> play(Sfx sfx) async => played.add(sfx);
  @override
  Future<void> narrate(String? audioAsset) async {}
  @override
  void configure({required bool enabled, required double sfxVolume, required double musicVolume}) {}
  @override
  Future<void> stopAll() async {}
}

class AudioPlayersService implements AudioService {
  final _sfx = AudioPlayer(playerId: 'sfx');
  final _voice = AudioPlayer(playerId: 'voice');
  bool _enabled = true;
  double _sfxVolume = 0.8;

  static const _files = {
    Sfx.tap: 'audio/sfx/tap.wav',
    Sfx.placeOk: 'audio/sfx/place_ok.wav',
    Sfx.tryAgain: 'audio/sfx/try_again.wav',
    Sfx.complete: 'audio/sfx/complete.wav',
    Sfx.stamp: 'audio/sfx/stamp.wav',
  };

  @override
  void configure({required bool enabled, required double sfxVolume, required double musicVolume}) {
    _enabled = enabled;
    _sfxVolume = sfxVolume;
  }

  @override
  Future<void> play(Sfx sfx) async {
    if (!_enabled) return;
    try {
      await _sfx.stop();
      await _sfx.play(AssetSource(_files[sfx]!), volume: _sfxVolume);
    } catch (_) {
      // El audio nunca debe romper el juego.
    }
  }

  @override
  Future<void> narrate(String? audioAsset) async {
    if (!_enabled || audioAsset == null) return;
    try {
      await _voice.stop();
      await _voice.play(AssetSource(audioAsset.replaceFirst('assets/', '')));
    } catch (_) {}
  }

  @override
  Future<void> stopAll() async {
    await _sfx.stop();
    await _voice.stop();
  }
}
