from flask import Flask, request, jsonify
from flask_cors import CORS
import time

from database import setup_database, get_suggestions, get_trending
from cache import cache_ring
from batch_writer import add_to_buffer, get_stats, start_batch_writer, flush_buffer
from dataset_loader import load_dataset

app = Flask(__name__)
CORS(app)

@app.route("/suggest", methods=["GET"])
def suggest():
    prefix = request.args.get("q", "").strip()

    if not prefix:
        return jsonify([])

    prefix_lower = prefix.lower()

    node, hit, cached_data = cache_ring.get(prefix_lower)

    if hit:
        return jsonify({
            "suggestions": cached_data,
            "cache": {"hit": True, "node": node}
        })

    start = time.time()
    suggestions = get_suggestions(prefix_lower)
    latency_ms = round((time.time() - start) * 1000, 2)

    cache_ring.set(prefix_lower, suggestions)

    return jsonify({
        "suggestions": suggestions,
        "cache": {"hit": False, "node": node},
        "latency_ms": latency_ms
    })

@app.route("/search", methods=["POST"])
def search():
    data = request.get_json()

    if not data or "query" not in data:
        return jsonify({"error": "query field is required"}), 400

    query_text = data["query"].strip()

    if not query_text:
        return jsonify({"error": "query cannot be empty"}), 400

    add_to_buffer(query_text)

    for i in range(1, len(query_text) + 1):
        cache_ring.invalidate(query_text[:i].lower())

    return jsonify({"message": "Searched"})

@app.route("/cache/debug", methods=["GET"])
def cache_debug():
    prefix = request.args.get("prefix", "").strip()

    if not prefix:
        return jsonify({"error": "prefix is required"}), 400

    prefix_lower = prefix.lower()
    node, hit, _ = cache_ring.get(prefix_lower)

    return jsonify({
        "prefix": prefix_lower,
        "node": node,
        "hit": hit,
        "ring_info": cache_ring.get_ring_info()
    })

@app.route("/trending", methods=["GET"])
def trending():
    node, hit, cached_data = cache_ring.get("__trending__")

    if hit:
        return jsonify({"trending": cached_data, "cache_hit": True})

    results = get_trending()
    cache_ring.set("__trending__", results)

    return jsonify({"trending": results, "cache_hit": False})

@app.route("/stats", methods=["GET"])
def stats():
    batch_stats = get_stats()
    ring_info = cache_ring.get_ring_info()
    cache_total = sum(info["size"] for info in ring_info.values())

    return jsonify({
        "batch_writer": batch_stats,
        "cache": {
            "total_cached_prefixes": cache_total,
            "nodes": ring_info
        }
    })

@app.route("/flush", methods=["POST"])
def manual_flush():
    flush_buffer()
    return jsonify({"message": "Buffer flushed to database"})

if __name__ == "__main__":
    print("Setting up database...")
    setup_database()

    print("Loading dataset...")
    load_dataset()

    print("Starting batch writer...")
    start_batch_writer()

    print("Server running at http://localhost:8000")
    app.run(debug=False, port=8000)
