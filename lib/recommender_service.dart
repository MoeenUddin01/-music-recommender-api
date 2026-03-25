import 'dart:convert';
import 'dart:math';
import 'package:flutter/services.dart';

class RecommenderService {
  Map<String, List<double>> _features = {};

  Future<void> loadFeatures() async {
    final raw = await rootBundle.loadString('assets/features.json');
    final Map<String, dynamic> decoded = json.decode(raw);
    _features = decoded.map(
      (key, value) => MapEntry(
        key,
        (value as List).map((e) => (e as num).toDouble()).toList(),
      ),
    );
  }

  double _euclidean(List<double> v1, List<double> v2) {
    double sum = 0;
    for (int i = 0; i < v1.length; i++) {
      sum += pow(v1[i] - v2[i], 2);
    }
    return sqrt(sum);
  }

  List<String> getRecs(String name) {
    final query = _features[name];
    if (query == null) return [];

    final distances = _features.entries
        .where((e) => e.key != name)
        .map((e) => MapEntry(e.key, _euclidean(query, e.value)))
        .toList()
      ..sort((a, b) => a.value.compareTo(b.value));

    return distances.take(5).map((e) => e.key).toList();
  }
}
