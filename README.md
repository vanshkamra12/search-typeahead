# Search Typeahead System

A real-time search typeahead system with distributed caching, recency-aware trending, and batch writes.

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python + Flask |
| Database | SQLite |
| Cache | In-memory consistent hashing (3 logical nodes) |
| Frontend | Plain HTML + CSS + JavaScript |

## How to Run

```bash
cd backend
pip3 install -r requirements.txt
python3 app.py
```

Then open `frontend/index.html` in your browser.

The server starts at `http://localhost:8000` and automatically loads 100,000 queries on first run.

## Architecture

```
User (Browser)
     |
     | types prefix (debounced 250ms)
     v
Frontend (HTML/CSS/JS)
     |
     | GET /suggest?q=<prefix>
     v
Flask API (app.py)
     |
     |---> Consistent Hash Ring (cache.py)
     |         3 nodes: Node-1, Node-2, Node-3
     |         50 virtual nodes each (MD5 hashing)
     |
     | Cache HIT? Return instantly
     | Cache MISS? Query SQLite
     |
     v
SQLite Database (queries.db)
     |
     | SELECT ... WHERE query_text LIKE prefix%
     | ORDER BY score DESC LIMIT 10
     v
Response + cache.set(prefix, results)

POST /search --> Buffer (dict in memory)
                      |
                      | every 10s or 50 items
                      v
                SQLite (aggregated upsert)
                + cache invalidation
```

## APIs

| API | Method | Description |
|-----|--------|-------------|
| `/suggest?q=<prefix>` | GET | Returns top 10 prefix-matching suggestions sorted by score |
| `/search` | POST | Records query in buffer, returns `{"message": "Searched"}` |
| `/cache/debug?prefix=<prefix>` | GET | Shows which cache node owns the prefix and hit/miss status |
| `/trending` | GET | Returns top 10 trending queries by recency-aware score |
| `/stats` | GET | Batch write stats, cache hit counts, write reduction % |
| `/flush` | POST | Manually flush write buffer to database |

## Dataset

Auto-generated synthetic dataset with 100,000 queries covering:
- Programming languages and frameworks (with suffixes like "tutorial", "interview questions", "2024")
- Tech products with variants (price, review, buy, specs)
- DevOps tools × cloud providers
- City-based job/hotel/restaurant searches
- Cross-topic comparisons (e.g., "python vs java")

Each query has a `count` (total all-time searches) and `recent_count` (searches in the last hour).

## Design Decisions

### Consistent Hashing
3 logical cache nodes. Each node has 50 virtual positions on an MD5 hash ring. A prefix key is hashed → position on ring → nearest node clockwise. Even if a node is added or removed, only keys near that point need to be remapped.

**Viva answer**: "I use MD5 to hash the prefix to a number. I place 3 nodes on a ring, each with 50 virtual copies to prevent hotspots. The prefix goes to the nearest node clockwise on the ring."

### Trending (Recency-Aware)
```
score = 0.7 × total_count + 0.3 × recent_count
```
`recent_count` increases on every search. After each batch flush, queries older than 1 hour have their `recent_count` decayed by 50%. This ensures a query trending right now ranks higher than an old popular one, but old popular queries are not permanently suppressed.

**Viva answer**: "I combine all-time count (70%) with recent activity (30%). Recent count decays by half every hour so trending boost fades naturally."

### Batch Writes
Search submissions go into an in-memory Python dictionary (the buffer). A background thread checks every 10 seconds — if there's anything in the buffer, it aggregates and writes to SQLite in one transaction, then clears the buffer.

**Trade-off**: If the server crashes before flush, buffered data is lost. For a production system, you'd use a persistent queue like Redis or Kafka.

**Viva answer**: "Instead of 100 DB writes for 100 searches, I buffer them and do 1 write with count+100. A background thread flushes every 10 seconds."

## Performance

| Metric | Value |
|--------|-------|
| Suggestion latency (cache miss) | ~1-3ms |
| Suggestion latency (cache hit) | < 0.1ms |
| Write reduction (50 searches → 1 DB write) | ~98% |
| Dataset size | 100,000 queries |
| Cache nodes | 3 (Node-1, Node-2, Node-3) |
| Virtual nodes per cache node | 50 |

## File Structure

```
search-typeahead/
├── backend/
│   ├── app.py              ← Flask routes
│   ├── database.py         ← SQLite queries
│   ├── cache.py            ← Consistent hash ring
│   ├── batch_writer.py     ← Buffer + background flush
│   ├── dataset_loader.py   ← 100k query generator
│   └── requirements.txt
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
└── README.md
```
