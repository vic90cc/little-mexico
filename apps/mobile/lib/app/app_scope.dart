import 'package:flutter/widgets.dart';

import 'app_controller.dart';

/// Inyección simple del controlador en el árbol (alternativa ligera a Riverpod, ver DECISIONS.md).
class AppScope extends InheritedNotifier<AppController> {
  const AppScope({super.key, required AppController controller, required super.child}) : super(notifier: controller);

  static AppController of(BuildContext context) => context.dependOnInheritedWidgetOfExactType<AppScope>()!.notifier!;
  static AppController read(BuildContext context) => context.getInheritedWidgetOfExactType<AppScope>()!.notifier!;
}
