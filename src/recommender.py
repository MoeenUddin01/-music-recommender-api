from __future__ import annotations

import json
from pathlib import Path

import faiss
import numpy as np


class MFCCRecommender:
    """Recommender system using MFCC features and FAISS similarity search."""

    def __init__(self, features_path: str | Path):
        """Initializes the recommender.

        Args:
            features_path: Path to the JSON file containing song features.
        """
        self.features_path = Path(features_path)
        self.features: dict[str, list[float]] = {}
        self.song_names: list[str] = []
        self.index: faiss.Index | None = None
        self.dimension: int = 13

        self._load_features()
        self._build_index()

    def _load_features(self) -> None:
        """Loads features from the JSON file."""
        if not self.features_path.exists():
            print(f"Warning: Features file not found at {self.features_path}")
            return

        with open(self.features_path, "r") as f:
            self.features = json.load(f)
        
        self.song_names = list(self.features.keys())
        print(f"Loaded {len(self.song_names)} songs from features.")

    def _build_index(self) -> None:
        """Builds the FAISS index for similarity search."""
        if not self.features:
            return

        # Convert features to a numpy array (N, 13)
        data = np.array([self.features[name] for name in self.song_names]).astype("float32")
        
        # Initialize FAISS IndexFlatL2 (Euclidean distance)
        self.index = faiss.IndexFlatL2(self.dimension)
        self.index.add(data)
        print(f"FAISS index built with {self.index.ntotal} vectors.")

    def get_user_profile(self, liked_songs: list[str]) -> np.ndarray | None:
        """Calculates a user preference vector based on liked songs.

        Args:
            liked_songs: List of song names (keys in the features dict).

        Returns:
            A 13-dimensional numpy array representing the user's taste, or None.
        """
        valid_vectors = []
        for song in liked_songs:
            if song in self.features:
                valid_vectors.append(self.features[song])
            else:
                print(f"Warning: Song '{song}' not found in features.")

        if not valid_vectors:
            return None

        # Return the mean vector
        return np.mean(np.array(valid_vectors), axis=0).astype("float32")

    def recommend_by_name(
        self, 
        song_name: str, 
        top_n: int = 5
    ) -> list[dict]:
        """Helper to get recommendations using a single song name as the seed.

        Args:
            song_name: The name of the seed song.
            top_n: Number of recommendations to return.

        Returns:
            List of recommended songs.
        """
        if song_name not in self.features:
            print(f"Error: Song '{song_name}' not found in features.")
            return []
        
        return self.recommend([song_name], top_n=top_n)


def get_recommendations(song_name: str, top_n: int = 5) -> list[dict]:
    """Global helper function for the API to get recommendations.
    
    This function initializes the recommender and returns results.
    In a production app, we'd want to cache the recommender instance.
    """
    project_root = Path(__file__).parent.parent
    features_file = project_root / "data" / "processed" / "features.json"
    
    recommender = MFCCRecommender(features_file)
    return recommender.recommend_by_name(song_name, top_n=top_n)


if __name__ == "__main__":
    # Example usage
    project_root = Path(__file__).parent.parent
    features_file = project_root / "data" / "processed" / "features.json"
    
    recommender = MFCCRecommender(features_file)
    
    # Mock some liked songs (if any exist in features.json)
    if recommender.song_names:
        sample_likes = [recommender.song_names[0]]
        print(f"\nRecommendations for likes: {sample_likes}")
        recs = recommender.recommend(sample_likes, top_n=3)
        for r in recs:
            print(f"- {r['song']} (distance: {r['distance']:.4f})")
