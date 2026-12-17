import 'dart:math';

/// Reto de la puerta parental: número escrito EN PALABRAS que el adulto marca en dígitos.
/// Un niño preescolar (no lector) no puede resolverlo; un adulto lo hace en segundos.
/// Revisar contra políticas vigentes de Apple Kids / Google Play Families (docs/CHILD_SAFETY.md).
class ParentalChallenge {
  ParentalChallenge(this.value) : assert(value >= 21 && value <= 99);
  final int value;

  factory ParentalChallenge.random([Random? rnd]) {
    final r = rnd ?? Random.secure();
    int v;
    do {
      v = 21 + r.nextInt(79);
    } while (v % 10 == 0 || v ~/ 10 == v % 10); // evita múltiplos de 10 y dígitos repetidos
    return ParentalChallenge(v);
  }

  String get words => numberToSpanishWords(value);
  List<int> get digits => [value ~/ 10, value % 10];

  bool check(List<int> entered) => entered.length == 2 && entered[0] == digits[0] && entered[1] == digits[1];
}

const _units = ['cero', 'uno', 'dos', 'tres', 'cuatro', 'cinco', 'seis', 'siete', 'ocho', 'nueve'];
const _teens = ['diez', 'once', 'doce', 'trece', 'catorce', 'quince', 'dieciséis', 'diecisiete', 'dieciocho', 'diecinueve'];
const _twenties = ['veinte', 'veintiuno', 'veintidós', 'veintitrés', 'veinticuatro', 'veinticinco', 'veintiséis', 'veintisiete', 'veintiocho', 'veintinueve'];
const _tens = ['', '', 'veinte', 'treinta', 'cuarenta', 'cincuenta', 'sesenta', 'setenta', 'ochenta', 'noventa'];

String numberToSpanishWords(int n) {
  if (n < 0 || n > 99) throw RangeError.range(n, 0, 99);
  if (n < 10) return _units[n];
  if (n < 20) return _teens[n - 10];
  if (n < 30) return _twenties[n - 20];
  final t = n ~/ 10, u = n % 10;
  return u == 0 ? _tens[t] : '${_tens[t]} y ${_units[u]}';
}
