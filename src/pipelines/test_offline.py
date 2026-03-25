from __future__ import annotations

import json
from pathlib import Path

import numpy as np


def load_features(file_path: Path) -> dict[str, list[float]]:
    """Loads song features from a JSON file.

    Args:
        file_path (Path): Path to the features.json file.

    Returns:
        dict[str, list[float]]: A dictionary mapping song names to MFCC vectors.

    Raises:
        FileNotFoundError: If the features file does not exist.
    """
    if not file_path.exists():
        raise FileNotFoundError(f"Features file not found at {file_path}")

    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)


def calculate_similarity(
    query_vector: np.ndarray, all_features: dict[str, list[float]], top_n: int = 5
) -> list[tuple[str, float]]:
    """Calculates Euclidean distance and returns top N similar songs.

    Args:
        query_vector (np.ndarray): The feature vector of the query song.
        all_features (dict[str, list[float]]): Dictionary of all song features.
        top_n (int): Number of top similar songs to return. Defaults to 5.

    Returns:
        list[tuple[str, float]]: List of tuples containing (song_name, distance).
    """
    distances = []

    for song_name, vector in all_features.items():
        song_vector = np.array(vector)
        # Calculate Euclidean distance
        distance = float(np.linalg.norm(query_vector - song_vector))
        distances.append((song_name, distance))

    # Sort by distance (ascending)
    distances.sort(key=lambda x: x[1])

    return distances


def main() -> None:
    """Main execution function for the similarity test script."""
    features_path = Path("data/processed/features.json")

    try:
        features = load_features(features_path)
    except FileNotFoundError as e:
        print(e)
        return

    print(f"Loaded {len(features)} songs from {features_path}")

    song_name = input("Enter a song name from the dataset (e.g., Blues-TRCRAIR128F935713E.mp3): ").strip()

    if song_name not in features:
        print(f"Error: Song '{song_name}' not found in the database.")
        return

    query_vector = np.array(features[song_name])

    # Remove the query song from features to avoid recommending itself
    other_features = {k: v for k, v in features.items() if k != song_name}

    similar_songs = calculate_similarity(query_vector, other_features, top_n=5)

    print(f"\nTop 5 songs similar to '{song_name}':")
    for i, (name, dist) in enumerate(similar_songs[:5], 1):
        print(f"{i}. {name} (Distance: {dist:.4f})")


if __name__ == "__main__":
    main()
