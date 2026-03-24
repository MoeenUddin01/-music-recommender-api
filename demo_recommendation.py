from __future__ import annotations

import json
from pathlib import Path
import numpy as np
from src.recommender import MFCCRecommender


def run_demo():
    """Runs a demo of the recommendation system."""
    project_root = Path(__file__).parent
    features_file = project_root / "data" / "processed" / "features.json"
    
    # Check if features exist
    if not features_file.exists():
        print(f"Error: Features file not found at {features_file}")
        print("Please run the feature extraction pipeline first:")
        print("python -m src.pipelines.extract_features")
        return

    # Initialize recommender
    recommender = MFCCRecommender(features_file)
    
    if not recommender.song_names:
        print("No songs found in features.json. Please add some .mp3 files to data/raw/ and re-run extraction.")
        return

    # Take a sample song to simulate "likes"
    sample_song = recommender.song_names[0]
    print(f"\n[DEMO] Simulating user who likes: '{sample_song}'")
    
    # Get recommendations
    recs = recommender.recommend([sample_song], top_n=3)
    
    print("\n[DEMO] Top 3 Recommendations:")
    if not recs:
        print("No recommendations found.")
    for i, r in enumerate(recs):
        print(f"{i+1}. {r['song']} (Distance: {r['distance']:.4f})")


if __name__ == "__main__":
    run_demo()
