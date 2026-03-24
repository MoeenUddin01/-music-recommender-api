from __future__ import annotations

import logging
from flask import Flask, jsonify, request
from src.recommender import get_recommendations

app = Flask(__name__)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@app.route("/recommend/<string:song_name>", methods=["GET"])
def recommend_songs(song_name: str):
    """API endpoint to get song recommendations.

    Args:
        song_name: The name of the song to use as a seed for recommendations.

    Returns:
        JSON response with a list of recommended songs.
    """
    logger.info(f"Received recommendation request for song: {song_name}")
    
    try:
        # Get top 5 recommendations
        recommendations = get_recommendations(song_name, top_n=5)
        
        if not recommendations:
            return jsonify({
                "status": "error",
                "message": f"No recommendations found for '{song_name}'. Ensure the song exists in the database."
            }), 404

        return jsonify({
            "status": "success",
            "seed_song": song_name,
            "recommendations": recommendations
        })

    except Exception as e:
        logger.error(f"Error processing recommendation: {e}")
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


@app.route("/health", methods=["GET"])
def health_check():
    """Simple health check endpoint."""
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    # Hugging Face Spaces uses port 7860 by default
    import os
    port = int(os.environ.get("PORT", 7860))
    
    print(f"\nStarting Music Recommendation API on port {port}...")
    print("Accessible via your local IP or Hugging Face Spaces URL.")
    app.run(host="0.0.0.0", port=port, debug=False)
