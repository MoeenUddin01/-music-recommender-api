---
title: Music Recommender API
emoji: 🎵
colorFrom: indigo
colorTo: purple
sdk: docker
pinned: false
---

# 🎵 Music Recommendation API

An AI-powered music recommendation API that uses **MFCC audio features** and **FAISS similarity search** to deliver real-time song recommendations — deployed as a Docker container on Hugging Face Spaces.

## 🚀 Live API

**Base URL:**
```
https://moeenuddin01-music-recommender-api.hf.space
```

## 📡 Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Welcome page & endpoint docs |
| `GET` | `/health` | Health check |
| `GET` | `/recommend/<song_name>` | Get top 5 song recommendations |

### Get Recommendations

```
GET /recommend/<song_name>
```

**Example Request:**
```
GET https://moeenuddin01-music-recommender-api.hf.space/recommend/Shape%20of%20You
```

**Example Response:**
```json
{
  "status": "success",
  "seed_song": "Shape of You",
  "recommendations": [
    { "song": "Song Title 1", "distance": 0.12 },
    { "song": "Song Title 2", "distance": 0.34 }
  ]
}
```

## 📱 Flutter Integration

Add the `http` package to `pubspec.yaml`, then use the following snippet:

```dart
import 'dart:convert';
import 'package:http/http.dart' as http;

Future<List> getSongRecommendations(String songName) async {
  final url = Uri.parse(
    'https://moeenuddin01-music-recommender-api.hf.space/recommend/${Uri.encodeComponent(songName)}',
  );
  final response = await http.get(url);
  if (response.statusCode == 200) {
    final data = json.decode(response.body);
    return data['recommendations'];
  }
  throw Exception('Failed to fetch recommendations');
}
```

## 🏗️ Tech Stack

| Layer | Technology |
|-------|------------|
| Feature Extraction | Librosa (MFCC) |
| Similarity Search | FAISS |
| API Framework | Flask |
| Deployment | Docker on Hugging Face Spaces |

## 📁 Project Structure

```
songs_red/
├── main.py                  # Flask API server
├── Dockerfile               # Container build instructions
├── requirements.txt         # Python dependencies
├── src/
│   ├── recommender.py       # FAISS-based recommendation engine
│   └── pipelines/
│       └── extract_features.py  # MFCC feature extraction
└── data/
    └── processed/
        └── features.json    # Pre-computed song features
```

## ⚙️ Running Locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

The API will be available at `http://localhost:7860`.
