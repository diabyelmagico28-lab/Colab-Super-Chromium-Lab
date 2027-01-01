import 'package:flutter/material.dart';

void main() {
  runApp(MyApp());
}

class MyApp extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      home: Scaffold(
        appBar: AppBar(title: Text('Offline Counter')),
        body: Center(
          child: CounterWidget(),
        ),
      ),
    );
  }
}

class CounterWidget extends StatefulWidget {
  @override
  _CounterWidgetState createState() => _CounterWidgetState();
}

class _CounterWidgetState extends State<CounterWidget> {
  int _counter = 0;

  void _incrementCounter() {
    setState(() {
      _counter += 1;
    });
  }

  void _resetCounter() {
    setState(() {
      _counter = 0;
    });
  }

  @override
  Widget build(BuildContext context) {
    return Column(
      mainAxisAlignment: MainAxisAlignment.center,
      children: <Widget>[
        Text(
          'Counter Value',
          style: TextStyle(fontSize: 24),
        ),
        SizedBox(height: 10),
        Text(
          '$_counter',
          key: ValueKey('counter-value'),
          style: TextStyle(fontSize: 48),
        ),
        SizedBox(height: 20),
        ElevatedButton(
          key: ValueKey('increment'),
          onPressed: _incrementCounter,
          child: Text('Increment'),
        ),
        SizedBox(height: 10),
        ElevatedButton(
          key: ValueKey('reset'),
          onPressed: _resetCounter,
          child: Text('Reset'),
        ),
      ],
    );
  }
}
