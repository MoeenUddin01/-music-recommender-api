import librosa
import sys

file_path = "data/raw/Blues/Blues-TRSGTXQ128F9331218.mp3"
print(f"Testing librosa.load on: {file_path}", flush=True)
try:
    y, sr = librosa.load(file_path, sr=None)
    print(f"Success! Sample rate: {sr}, Duration: {len(y)/sr:.2f}s", flush=True)
except Exception as e:
    print(f"Failed! Error: {e}", flush=True)
    sys.exit(1)
