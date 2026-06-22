import random
import os
from database import get_connection, is_dataset_loaded

TOPICS = [
    "python", "javascript", "java", "react", "nodejs", "docker", "kubernetes",
    "machine learning", "deep learning", "neural network", "data science",
    "artificial intelligence", "sql", "nosql", "mongodb", "postgresql",
    "redis", "elasticsearch", "kafka", "microservices", "api design",
    "rest api", "graphql", "typescript", "golang", "rust", "swift", "kotlin",
    "flutter", "android", "ios", "web development", "backend", "frontend",
    "full stack", "devops", "aws", "azure", "google cloud", "linux", "git",
    "github", "ci cd", "jenkins", "terraform", "ansible", "nginx", "apache",
    "firebase", "supabase", "nextjs", "vuejs", "angular", "svelte", "webpack",
    "vite", "babel", "eslint", "jest", "selenium", "cypress", "postman",
    "spring boot", "flask", "django", "express", "laravel", "rails", "dotnet",
    "c programming", "c++ tutorial", "data structures", "algorithms",
    "binary search", "sorting", "dynamic programming", "greedy algorithm",
    "graph theory", "tree traversal", "linked list", "hash map", "heap",
    "system design", "low level design", "high level design", "design patterns",
    "clean code", "agile", "scrum", "object oriented programming", "functional programming",
    "blockchain", "ethereum", "solidity", "web3", "cryptocurrency", "bitcoin",
    "chatgpt", "openai", "langchain", "stable diffusion", "generative ai",
    "opencv", "tensorflow", "pytorch", "keras", "scikit learn", "pandas",
    "numpy", "matplotlib", "seaborn", "tableau", "power bi", "excel vba",
    "sql server", "oracle database", "mysql", "sqlite", "cassandra", "dynamodb",
    "rabbitmq", "celery", "websocket", "grpc", "protobuf", "swagger",
    "oauth", "jwt token", "ssl tls", "https security", "cors",
    "cybersecurity", "ethical hacking", "penetration testing", "network security",
    "tcp ip", "dns resolution", "load balancer", "reverse proxy", "cdn",
    "caching strategies", "database indexing", "query optimization", "sharding",
    "replication", "consistency", "availability", "partition tolerance",
    "cap theorem", "eventual consistency", "acid properties", "transactions",
    "html", "css", "bootstrap", "tailwind css", "material ui", "chakra ui",
    "sass", "less", "postcss", "figma", "adobe xd", "sketch", "ui design",
    "ux design", "responsive design", "accessibility", "seo optimization",
    "web performance", "lazy loading", "code splitting", "tree shaking",
    "pwa", "service worker", "web assembly", "three js", "d3 js",
    "socket io", "webrtc", "electron", "tauri", "react native",
    "expo", "ionic", "capacitor", "cordova", "xamarin",
    "unity", "unreal engine", "game development", "opengl", "vulkan"
]

PRODUCTS = [
    "iphone", "iphone 15", "iphone 14", "iphone 13", "iphone 12",
    "iphone charger", "iphone case", "iphone screen protector",
    "samsung galaxy s24", "samsung galaxy s23", "samsung galaxy a54",
    "macbook pro", "macbook air m2", "ipad pro", "ipad air", "ipad mini",
    "apple watch series 9", "apple watch ultra", "airpods pro 2",
    "airpods max", "airpods 3rd gen", "sony wh1000xm5", "bose qc45",
    "dell xps 15", "hp spectre", "lenovo thinkpad x1", "asus rog zephyrus",
    "acer predator", "msi gaming laptop", "razer blade", "alienware",
    "nvidia rtx 4090", "nvidia rtx 4080", "nvidia rtx 3080",
    "amd rx 7900 xt", "amd ryzen 9 7950x", "intel core i9 13900k",
    "gaming mouse", "mechanical keyboard", "gaming headset", "gaming chair",
    "4k monitor", "ultrawide monitor", "curved monitor", "portable monitor",
    "webcam hd", "ring light", "blue yeti microphone", "stream deck",
    "usb c hub", "thunderbolt dock", "ssd 2tb", "nvme ssd",
    "ddr5 ram", "graphics card", "cpu cooler", "atx case",
    "playstation 5", "xbox series x", "nintendo switch oled", "steam deck",
    "gopro hero 12", "dji mini 4 pro", "insta360 camera",
    "canon eos r6", "nikon z6", "sony a7iv", "fujifilm xt5",
    "kindle paperwhite", "kindle scribe", "apple tv 4k",
    "chromecast 4k", "google nest hub", "amazon echo dot",
    "fitbit charge 6", "garmin forerunner", "apple watch se",
    "oneplus 12", "pixel 8 pro", "xiaomi 14 pro",
    "smart tv 55 inch", "lg oled c3", "samsung qled",
    "soundbar", "home theatre", "projector 4k", "wifi router",
    "mesh wifi", "nas storage", "raspberry pi", "arduino"
]

SUFFIXES = [
    "tutorial", "guide", "for beginners", "advanced tutorial", "course",
    "free course", "online course", "certification", "2024", "2025",
    "examples", "projects", "interview questions", "cheat sheet",
    "tips and tricks", "best practices", "documentation", "crash course",
    "full course", "roadmap", "setup", "installation", "configuration",
    "vs code setup", "download", "price", "review", "comparison",
    "alternatives", "pros and cons", "use cases", "architecture",
    "performance", "optimization", "debugging", "error fix",
    "step by step", "complete guide", "quick start", "reference",
    "api reference", "github", "open source", "community", "forum"
]

ACTIONS = [
    "how to learn", "best way to learn", "learn", "top 10",
    "what is", "how to use", "how to install", "how to configure",
    "how to fix", "how to debug", "how to optimize", "how to build",
    "how to create", "how to deploy", "how to run", "how to test",
    "difference between", "when to use", "why use", "introduction to",
    "getting started with", "beginner guide to", "advanced guide to",
    "best resources for", "free resources for", "jobs in", "career in",
    "salary of", "roadmap for", "projects for", "portfolio for"
]

CITIES = [
    "mumbai", "delhi", "bangalore", "hyderabad", "chennai", "kolkata",
    "pune", "ahmedabad", "jaipur", "surat", "lucknow", "chandigarh",
    "new york", "london", "tokyo", "paris", "singapore", "dubai",
    "toronto", "sydney", "berlin", "amsterdam", "san francisco",
    "seattle", "austin", "chicago", "boston", "miami", "los angeles"
]

YEARS = ["2022", "2023", "2024", "2025"]
LEVELS = ["beginner", "intermediate", "advanced", "expert"]
MODES = ["free", "paid", "online", "offline", "youtube", "udemy", "coursera"]

def generate_all_queries():
    queries = {}

    for topic in TOPICS:
        base = random.randint(10000, 100000)
        queries[topic] = base

        for suffix in SUFFIXES:
            queries[f"{topic} {suffix}"] = random.randint(500, base)

        for action in ACTIONS:
            queries[f"{action} {topic}"] = random.randint(500, base)

        for year in YEARS:
            queries[f"{topic} {year}"] = random.randint(1000, base)
            queries[f"{topic} tutorial {year}"] = random.randint(500, base // 2)

        for level in LEVELS:
            queries[f"{topic} for {level}s"] = random.randint(500, base // 2)
            queries[f"{level} {topic} tutorial"] = random.randint(300, base // 3)

        for mode in MODES:
            queries[f"{topic} {mode} course"] = random.randint(200, base // 3)

    for product in PRODUCTS:
        base = random.randint(20000, 100000)
        queries[product] = base
        queries[f"{product} price"] = random.randint(5000, base)
        queries[f"{product} review"] = random.randint(4000, base)
        queries[f"buy {product}"] = random.randint(3000, base)
        queries[f"best {product}"] = random.randint(2000, base)
        queries[f"{product} specs"] = random.randint(1000, base)
        queries[f"{product} vs"] = random.randint(800, base // 2)
        queries[f"{product} 2024"] = random.randint(500, base)
        queries[f"cheap {product}"] = random.randint(400, base // 2)
        queries[f"{product} discount"] = random.randint(300, base // 3)
        queries[f"{product} unboxing"] = random.randint(500, base // 2)
        queries[f"{product} problems"] = random.randint(200, base // 4)

    for city in CITIES:
        base = random.randint(5000, 60000)
        queries[f"restaurants in {city}"] = base
        queries[f"hotels in {city}"] = random.randint(3000, base)
        queries[f"things to do in {city}"] = random.randint(2000, base)
        queries[f"jobs in {city}"] = random.randint(4000, base)
        queries[f"apartments in {city}"] = random.randint(2000, base)
        queries[f"best colleges in {city}"] = random.randint(1000, base // 2)
        queries[f"weather in {city}"] = random.randint(3000, base)
        for topic in random.sample(TOPICS, 5):
            queries[f"{topic} jobs in {city}"] = random.randint(500, 20000)
            queries[f"{topic} developer {city}"] = random.randint(300, 15000)

    short_topics = [t for t in TOPICS if len(t) <= 10]
    for t1 in short_topics:
        for t2 in short_topics:
            if t1 != t2:
                key = f"{t1} vs {t2}"
                if len(key) < 35:
                    queries[key] = random.randint(1000, 40000)

    numbers = list(range(1, 51))
    top_topics = random.sample(TOPICS, 40)
    for topic in top_topics:
        for n in numbers:
            queries[f"top {n} {topic} projects"] = random.randint(200, 15000)
            queries[f"{n} {topic} interview questions"] = random.randint(100, 10000)
            queries[f"{topic} day {n}"] = random.randint(50, 5000)

    error_types = [
        "not working", "error fix", "cannot install", "import error",
        "module not found", "permission denied", "connection refused",
        "timeout error", "memory error", "syntax error", "runtime error",
        "type error", "null pointer", "segmentation fault", "build failed",
        "cors error", "403 forbidden", "404 not found", "500 internal error"
    ]
    for topic in TOPICS:
        for err in error_types:
            queries[f"{topic} {err}"] = random.randint(100, 20000)

    frameworks = ["docker", "kubernetes", "jenkins", "terraform", "ansible"]
    clouds = ["aws", "azure", "gcp", "digitalocean", "heroku", "vercel", "netlify"]
    for fw in frameworks:
        for cloud in clouds:
            queries[f"{fw} on {cloud}"] = random.randint(500, 25000)
            queries[f"deploy {fw} {cloud}"] = random.randint(300, 20000)
            queries[f"{fw} {cloud} tutorial"] = random.randint(200, 15000)

    print(f"Generated {len(queries)} unique queries.")
    return queries

def load_dataset():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) as cnt FROM queries")
    count = cursor.fetchone()["cnt"]
    conn.close()

    if count >= 100000:
        print(f"Dataset already loaded ({count} rows).")
        return

    print(f"Only {count} rows found. Loading full dataset...")
    queries = generate_all_queries()

    conn = get_connection()
    cursor = conn.cursor()

    batch = [(q.lower().strip(), c, 0) for q, c in queries.items() if q.strip()]

    cursor.executemany("""
        INSERT OR IGNORE INTO queries (query_text, total_count, recent_count)
        VALUES (?, ?, ?)
    """, batch)

    conn.commit()
    conn.close()
    print(f"Loaded {len(batch)} queries into the database.")
