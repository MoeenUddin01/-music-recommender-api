from __future__ import annotations

import logging
from flask import Flask, jsonify, request
from src.recommender import get_recommendations

app = Flask(__name__)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@app.route("/", methods=["GET"])
def index():
    """Root endpoint serving a simple welcome page."""
    html_content = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Music Recommender API</title>
        <style>
            body { font-family: system-ui, -apple-system, sans-serif; max-width: 800px; margin: 0 auto; padding: 2rem; line-height: 1.6; color: #333; }
            h1 { color: #4f46e5; }
            code { background: #f1f5f9; padding: 0.2rem 0.4rem; border-radius: 4px; color: #db2777; }
        </style>
    </head>
    <body>
        <h1>🎵 Music Recommender API</h1>
        <p>Welcome to the AI-powered Music Recommendation API. The service is correctly running!</p>
        <h2>Available Endpoints:</h2>
        <ul>
            <li><strong>Recommendation:</strong> <code>GET /recommend/&lt;song_name&gt;</code><br>Returns top 5 similar songs based on audio features.</li>
            <li><strong>Health Check:</strong> <code>GET /health</code><br>Returns the status of the API.</li>
        </ul>
        <p><em>Note: This is an API service designed to be consumed by other applications like mobile or web apps.</em></p>
    </body>
    </html>
    """
    return html_content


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
