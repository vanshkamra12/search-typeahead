import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "data", "queries.db")

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def setup_database():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS queries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            query_text TEXT UNIQUE NOT NULL,
            total_count INTEGER DEFAULT 0,
            recent_count INTEGER DEFAULT 0,
            last_searched TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

def is_dataset_loaded():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) as cnt FROM queries")
    row = cursor.fetchone()
    conn.close()
    return row["cnt"] > 0

def get_suggestions(prefix):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT query_text, total_count, recent_count,
               (0.7 * total_count + 0.3 * recent_count) AS score
        FROM queries
        WHERE LOWER(query_text) LIKE LOWER(?)
        ORDER BY score DESC
        LIMIT 10
    """, (prefix + "%",))
    rows = cursor.fetchall()
    conn.close()
    return [{"query": r["query_text"], "count": r["total_count"], "score": round(r["score"], 2)} for r in rows]

def get_trending():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT query_text, total_count, recent_count,
               (0.7 * total_count + 0.3 * recent_count) AS score
        FROM queries
        ORDER BY score DESC
        LIMIT 10
    """)
    rows = cursor.fetchall()
    conn.close()
    return [{"query": r["query_text"], "count": r["total_count"], "score": round(r["score"], 2)} for r in rows]

def upsert_query(query_text, count_to_add):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO queries (query_text, total_count, recent_count, last_searched)
        VALUES (?, ?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(query_text) DO UPDATE SET
            total_count = total_count + ?,
            recent_count = recent_count + ?,
            last_searched = CURRENT_TIMESTAMP
    """, (query_text, count_to_add, count_to_add, count_to_add, count_to_add))
    conn.commit()
    conn.close()

def decay_recent_counts():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE queries
        SET recent_count = CAST(recent_count * 0.5 AS INTEGER)
        WHERE last_searched < DATETIME('now', '-1 hour')
    """)
    conn.commit()
    conn.close()
