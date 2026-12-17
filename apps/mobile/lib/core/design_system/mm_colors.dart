import 'dart:ui';

/// Paleta oficial de Mágico México Kids (ver docs/DESIGN_SYSTEM.md).
/// Los tonos `deep` se usan para texto/contornos y garantizan contraste ≥ 4.5:1 sobre [cream].
abstract final class MMColors {
  static const rosa = Color(0xFFE83E8C);
  static const turquesa = Color(0xFF19B5B0);
  static const cempasuchil = Color(0xFFFFB52E);
  static const jade = Color(0xFF38A169);
  static const cenote = Color(0xFF2589BD);
  static const morado = Color(0xFF7954B3);
  static const crema = Color(0xFFFFF4DC);
  static const terracota = Color(0xFFD97745);

  // Ajustes de accesibilidad / profundidad
  static const cacao = Color(0xFF4A2C2A); // texto principal (contraste 11:1 sobre crema)
  static const rosaDeep = Color(0xFFB5246A);
  static const jadeDeep = Color(0xFF22703F);
  static const cenoteDeep = Color(0xFF155F87);
  static const cielo = Color(0xFFBFE8F2);
  static const cieloAlto = Color(0xFF8FD3E8);
  static const pasto = Color(0xFF7CC66B);
  static const pastoOscuro = Color(0xFF4E9F4A);
  static const piedra = Color(0xFFEBD9B4);
  static const sombra = Color(0x334A2C2A);

  /// Colores de juego: cada uno se acompaña SIEMPRE de un símbolo (accesibilidad daltonismo).
  static const gameColors = <String, Color>{
    'pink': rosa,
    'turquoise': turquesa,
    'yellow': cempasuchil,
    'green': jade,
    'blue': cenote,
    'purple': morado,
  };

  static Color lighten(Color c, [double amount = 0.2]) => Color.lerp(c, const Color(0xFFFFFFFF), amount)!;
  static Color darken(Color c, [double amount = 0.2]) => Color.lerp(c, const Color(0xFF000000), amount)!;
}
