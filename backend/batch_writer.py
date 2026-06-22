import threading
import time
from database import upsert_query, decay_recent_counts
from cache import cache_ring

buffer = {}
buffer_lock = threading.Lock()

BATCH_SIZE = 50
FLUSH_INTERVAL = 10

stats = {
    "total_writes": 0,
    "total_db_writes": 0,
    "batches_flushed": 0
}

def add_to_buffer(query_text):
    with buffer_lock:
        query_lower = query_text.strip().lower()
        if query_lower in buffer:
            buffer[query_lower] += 1
        else:
            buffer[query_lower] = 1
        stats["total_writes"] += 1
        current_size = len(buffer)

    if current_size >= BATCH_SIZE:
        flush_buffer()

def flush_buffer():
    with buffer_lock:
        if not buffer:
            return
        snapshot = dict(buffer)
        buffer.clear()

    for query_text, count in snapshot.items():
        upsert_query(query_text, count)
        stats["total_db_writes"] += 1

    stats["batches_flushed"] += 1
    cache_ring.invalidate_all()
    decay_recent_counts()

def background_flusher():
    while True:
        time.sleep(FLUSH_INTERVAL)
        flush_buffer()

def start_batch_writer():
    t = threading.Thread(target=background_flusher, daemon=True)
    t.start()

def get_stats():
    return {
        "buffer_size": len(buffer),
        "total_searches_received": stats["total_writes"],
        "total_db_writes": stats["total_db_writes"],
        "batches_flushed": stats["batches_flushed"],
        "write_reduction": round(
            (1 - stats["total_db_writes"] / max(stats["total_writes"], 1)) * 100, 2
        )
    }
