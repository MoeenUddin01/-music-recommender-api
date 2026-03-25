---
title: Music Recommender API
emoji: 🎵
colorFrom: indigo
colorTo: purple
sdk: docker
pinned: false
---

# 🎵 Songs Red — Music Recommendation System

An end-to-end music recommendation system combining a **Python feature-extraction backend**, a **Flask REST API** deployed on Hugging Face Spaces, and a **Flutter mobile app** with on-device similarity search and audio playback.

---

## 🏗️ Architecture

```
data/raw/<Genre>/<song>.mp3
        │
        ▼
  Librosa MFCC Extraction (13 coefficients)
        │
        ▼
data/processed/features.json   ──►  assets/features.json  (Flutter asset)
        │                                    │
        ▼                                    ▼
  Flask API (FAISS)               RecommenderService (Euclidean Distance)
  Hugging Face Spaces              Flutter App (on-device)
```

---

## 📱 Flutter App (`lib/`)

### Features
- **Dark UI** — deep blue/black gradient, glassmorphic bottom sheet
- **Grid of all songs** from `features.json` — tap to open recommendations
- **On-device recommender** — Euclidean distance over 13-dim MFCC vectors
- **Audio playback** — plays directly from `data/raw/<Genre>/` via `audioplayers`
- **Play/Pause toggle** — animated button in the bottom sheet; rec items highlight when active

### Key Files

| File | Role |
|------|------|
| `lib/main.dart` | UI — `HomeScreen`, `_SongTile`, `_RecsSheet`, `AudioPlayer` |
| `lib/recommender_service.dart` | Loads `features.json`, Euclidean distance, `getRecs()` |
| `pubspec.yaml` | Dependencies: `audioplayers`, `path_provider`, `glassmorphism` |
| `assets/features.json` | Pre-computed MFCC feature vectors (copy of `data/processed/`) |

### How Recommendations Work

```
getRecs("Blues-TRCRAIR128F935713E.mp3")
  → compute sqrt(Σ(v1[i] - v2[i])²) for all other songs
  → sort by distance ascending
  → return top 5 keys
```

### Run the Flutter App

```bash
flutter pub get
flutter run
```

> Songs are read directly from `data/raw/<Genre>/` — no bundling needed.

---

## 🚀 REST API (Hugging Face Spaces)

**Base URL:**
```
https://moeenuddin01-music-recommender-api.hf.space
```

### Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Welcome & docs |
| `GET` | `/health` | Health check |
| `GET` | `/recommend/<song_name>` | Top 5 recommendations |

### Example

```bash
GET /recommend/Blues-TRCRAIR128F935713E.mp3
```

```json
{
  "status": "success",
  "seed_song": "Blues-TRCRAIR128F935713E.mp3",
  "recommendations": [
    { "song": "Blues-TRUEUUK128F92FD462.mp3", "distance": 12.4 },
    { "song": "Blues-TRLUIBE128F4235949.mp3", "distance": 15.1 }
  ]
}
```

---

## 📁 Project Structure

```
songs_red/
├── lib/
│   ├── main.dart                  # Flutter UI + AudioPlayer
│   └── recommender_service.dart  # On-device MFCC recommender
├── assets/
│   ├── features.json              # MFCC vectors for Flutter
│   └── music/                     # (placeholder dir)
├── pubspec.yaml                   # Flutter dependencies
├── main.py                        # Flask API server
├── Dockerfile                     # HF Spaces container
├── requirements.txt               # Python dependencies
├── src/
│   ├── recommender.py             # FAISS search engine
│   └── pipelines/
│       └── extract_features.py    # Librosa MFCC extraction
└── data/
    ├── raw/<Genre>/               # Original MP3s (15 genres)
    └── processed/
        └── features.json          # Pre-computed feature vectors
```

---

## ⚙️ Backend Setup (Local)

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
# → http://localhost:7860
```

---

## 🎵 Generating `features.json` (Required First Step)

The `features.json` file holds the pre-computed MFCC vectors for every song. It is **not tracked by git** — you must generate it locally before running the app or API.

### 1. Prepare your MP3 files

Place your songs inside `data/raw/` organised by genre:

```
data/raw/
├── Blues/
│   ├── Blues-TRCRAIR128F935713E.mp3
│   └── ...
├── Classical/
│   └── ...
└── <Genre>/
    └── ...
```

### 2. Run the feature extraction pipeline

```bash
python -m src.pipelines.extract_features
```

This scans all MP3s under `data/raw/` recursively, extracts **13 MFCC coefficients** per song using Librosa, and writes the result to:

```
data/processed/features.json
```

### 3. Copy to Flutter assets

```bash
cp data/processed/features.json assets/features.json
```

The Flutter app reads from `assets/features.json` for on-device recommendations.

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|------------|
| Feature Extraction | Librosa (MFCC, 13 coefficients) |
| On-device Similarity | Euclidean Distance (Dart) |
| Cloud Similarity | FAISS |
| Mobile UI | Flutter 3 — `audioplayers`, `glassmorphism` |
| API Framework | Flask |
| Deployment | Docker on Hugging Face Spaces |
