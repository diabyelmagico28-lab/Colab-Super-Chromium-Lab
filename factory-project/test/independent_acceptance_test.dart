import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:counter_fixture/main.dart' as app;

void main() {
  testWidgets('Counter increments and resets correctly', (WidgetTester tester) async {
    app.main();
    await tester.pumpAndSettle();

    // Verify initial counter value
    expect(find.text('0'), findsOneWidget);

    // Tap Increment button twice
    await tester.tap(find.byKey(ValueKey('increment')));
    await tester.pumpAndSettle();
    expect(find.text('1'), findsOneWidget);

    await tester.tap(find.byKey(ValueKey('increment')));
    await tester.pumpAndSettle();
    expect(find.text('2'), findsOneWidget);

    // Tap Reset button
    await tester.tap(find.byKey(ValueKey('reset')));
    await tester.pumpAndSettle();
    expect(find.text('0'), findsOneWidget);

    // Additional edge case: Reset when already zero
    await tester.tap(find.byKey(ValueKey('reset')));
    await tester.pumpAndSettle();
    expect(find.text('0'), findsOneWidget);
  });
}
