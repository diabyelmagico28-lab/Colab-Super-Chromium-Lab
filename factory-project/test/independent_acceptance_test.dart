import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:task_status_fixture/main.dart' as app;

void main() {
  testWidgets('Task status toggling', (WidgetTester tester) async {
    app.main();
    await tester.pumpAndSettle();

    // Initial state check
    expect(find.text('Pending'), findsOneWidget);
    expect(find.text('Read a book'), findsOneWidget);
    expect(find.byKey(ValueKey('task-toggle')), findsOneWidget);

    // Toggle to Done
    await tester.tap(find.byKey(ValueKey('task-toggle')));
    await tester.pumpAndSettle();
    expect(find.text('Done'), findsOneWidget);

    // Toggle back to Pending
    await tester.tap(find.byKey(ValueKey('task-toggle')));
    await tester.pumpAndSettle();
    expect(find.text('Pending'), findsOneWidget);

    // Additional edge case: Toggle when already Pending
    await tester.tap(find.byKey(ValueKey('task-toggle')));
    await tester.pumpAndSettle();
    expect(find.text('Done'), findsOneWidget);

    // Additional edge case: Toggle when already Done
    await tester.tap(find.byKey(ValueKey('task-toggle')));
    await tester.pumpAndSettle();
    expect(find.text('Pending'), findsOneWidget);
  });
}
