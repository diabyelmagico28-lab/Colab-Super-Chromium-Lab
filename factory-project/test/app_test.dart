import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:task_status_fixture/main.dart' as app;

void main() {
  testWidgets('Task Status App', (WidgetTester tester) async {
    app.main();

    await tester.pumpAndSettle();

    // Initial state
    expect(find.text('Pending'), findsOneWidget);
    expect(find.text('Read a book'), findsOneWidget);
    expect(find.byKey(ValueKey('task-toggle')), findsOneWidget);

    // Tap the Toggle button
    await tester.tap(find.byKey(ValueKey('task-toggle')));
    await tester.pumpAndSettle();

    // State after first tap
    expect(find.text('Done'), findsOneWidget);

    // Tap the Toggle button again
    await tester.tap(find.byKey(ValueKey('task-toggle')));
    await tester.pumpAndSettle();

    // State after second tap
    expect(find.text('Pending'), findsOneWidget);
  });
}
