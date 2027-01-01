import 'package:flutter/material.dart';

void main() {
  runApp(MyApp());
}

class MyApp extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      home: Scaffold(
        appBar: AppBar(title: Text('Task Status App')),
        body: TaskStatusWidget(),
      ),
    );
  }
}

class TaskStatusWidget extends StatefulWidget {
  @override
  _TaskStatusWidgetState createState() => _TaskStatusWidgetState();
}

class _TaskStatusWidgetState extends State<TaskStatusWidget> {
  String _status = 'Pending';

  void _toggleStatus() {
    setState(() {
      _status = _status == 'Pending' ? 'Done' : 'Pending';
    });
  }

  @override
  Widget build(BuildContext context) {
    return Center(
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: <Widget>[
          Text(
            'Read a book',
            style: TextStyle(fontSize: 24),
            key: ValueKey('task-name'),
          ),
          SizedBox(height: 20),
          Text(
            _status,
            style: TextStyle(fontSize: 24),
            key: ValueKey('task-status'),
          ),
          SizedBox(height: 20),
          Switch(
            value: _status == 'Done',
            onChanged: (bool value) {
              _toggleStatus();
            },
            key: ValueKey('task-toggle'),
          ),
        ],
      ),
    );
  }
}
