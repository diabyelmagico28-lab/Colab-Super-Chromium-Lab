import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:counter_fixture/main.dart' as app;

void main() {
  testWidgets('Counter functionality test', (WidgetTester tester) async {
    app.main();
    await tester.pumpAndSettle();

    // Open app => counter shows 0
    expect(find.descendant(of: find.byKey(ValueKey('counter-value')), matching: find.text('0'), matchRoot: true), findsOneWidget);

    // Tap Increment twice => counter shows 2
    await tester.tap(find.byKey(ValueKey('increment')));
    await tester.pumpAndSettle();
    await tester.tap(find.byKey(ValueKey('increment')));
    await tester.pumpAndSettle();
    expect(find.descendant(of: find.byKey(ValueKey('counter-value')), matching: find.text('2'), matchRoot: true), findsOneWidget);

    // Tap Reset => counter shows 0
    await tester.tap(find.byKey(ValueKey('reset')));
    await tester.pumpAndSettle();
    expect(find.descendant(of: find.byKey(ValueKey('counter-value')), matching: find.text('0'), matchRoot: true), findsOneWidget);
  });
}
