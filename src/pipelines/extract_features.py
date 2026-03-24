from __future__ import annotations

import json
import logging
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor, as_completed

import librosa
import numpy as np


def process_single_file(file_path: Path, n_mfcc: int) -> tuple[str, list[float]] | None:
    """Processes a single MP3 file to extract MFCC features.

    Args:
        file_path: Path to the .mp3 file.
        n_mfcc: Number of MFCC coefficients.

    Returns:
        A tuple of (filename, features) or None if extraction fails.
    """
    try:
        # Load the audio file
        y, sr = librosa.load(file_path, sr=None)
        # Extract MFCCs
        mfccs = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=n_mfcc)
        # Calculate the mean of each coefficient across time
        mfcc_mean = np.mean(mfccs, axis=1)
        return file_path.name, mfcc_mean.tolist()
    except Exception as e:
        print(f"Error processing {file_path.name}: {e}", flush=True)
        return None


def extract_mfcc_features(
    raw_dir: str | Path,
    output_path: str | Path,
    n_mfcc: int = 13,
    max_workers: int | None = None
) -> None:
    """Extracts MFCC features from MP3 files using multiprocessing.

    Args:
        raw_dir: Directory containing .mp3 files.
        output_path: Path to save the extracted features JSON.
        n_mfcc: Number of MFCC coefficients to extract.
        max_workers: Maximum number of processes to use.
    """
    raw_path = Path(raw_dir)
    features_output_path = Path(output_path)
    features_output_path.parent.mkdir(parents=True, exist_ok=True)

    # Find all .mp3 files in the raw directory and its subdirectories
    mp3_files = list(raw_path.rglob("*.mp3"))
    if not mp3_files:
        print(f"No .mp3 files found in {raw_dir}", flush=True)
        return

    print(f"Found {len(mp3_files)} MP3 files. Starting parallel extraction...", flush=True)

    features = {}
    with ProcessPoolExecutor(max_workers=max_workers) as executor:
        # Submit all tasks
        futures = {executor.submit(process_single_file, f, n_mfcc): f for f in mp3_files}
        
        for i, future in enumerate(as_completed(futures)):
            result = future.result()
            if result:
                song_name, mfcc_list = result
                features[song_name] = mfcc_list
            
            if (i + 1) % 10 == 0 or i + 1 == len(mp3_files):
                print(f"[{i+1}/{len(mp3_files)}] Completed", flush=True)

    # Save to JSON
    with open(features_output_path, "w") as f:
        json.dump(features, f, indent=4)
    
    print(f"Extraction complete. Features saved to {features_output_path}", flush=True)


if __name__ == "__main__":
    # Define paths relative to the project root
    project_root = Path(__file__).parent.parent.parent
    raw_data_dir = project_root / "data" / "raw"
    processed_file = project_root / "data" / "processed" / "features.json"

    extract_mfcc_features(raw_data_dir, processed_file)
