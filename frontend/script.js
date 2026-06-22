const API = "http://localhost:8000";

const searchInput = document.getElementById("search-input");
const searchBtn = document.getElementById("search-btn");
const dropdown = document.getElementById("suggestions-dropdown");
const suggestionsList = document.getElementById("suggestions-list");
const suggestionsMeta = document.getElementById("suggestions-meta");
const cacheTag = document.getElementById("cache-tag");
const searchResult = document.getElementById("search-result");
const resultQuery = document.getElementById("result-query");
const resultMessage = document.getElementById("result-message");
const trendingList = document.getElementById("trending-list");
const statsGrid = document.getElementById("stats-grid");
const cacheNodes = document.getElementById("cache-nodes");
const cacheResult = document.getElementById("cache-result");
const cachePrefixInput = document.getElementById("cache-prefix-input");

let selectedIndex = -1;
let debounceTimer = null;

function debounce(fn, delay) {
    return function(...args) {
        clearTimeout(debounceTimer);
        debounceTimer = setTimeout(() => fn.apply(this, args), delay);
    };
}

function highlightPrefix(text, prefix) {
    if (!prefix) return text;
    const lower = text.toLowerCase();
    const prefixLower = prefix.toLowerCase();
    if (!lower.startsWith(prefixLower)) return text;
    return `<span class="highlight">${text.slice(0, prefix.length)}</span>${text.slice(prefix.length)}`;
}

function formatCount(n) {
    if (n >= 1000000) return (n / 1000000).toFixed(1) + "M";
    if (n >= 1000) return (n / 1000).toFixed(1) + "K";
    return String(n);
}

function showDropdown(suggestions, cacheInfo, latency, prefix) {
    suggestionsList.innerHTML = "";
    selectedIndex = -1;

    if (!suggestions.length) {
        suggestionsList.innerHTML = `<li class="no-results">No suggestions found for "${prefix}"</li>`;
    } else {
        suggestions.forEach((s, i) => {
            const li = document.createElement("li");
            li.className = "suggestion-item";
            li.dataset.index = i;
            li.innerHTML = `
                <span class="suggestion-text">${highlightPrefix(s.query, prefix)}</span>
                <span class="suggestion-count">${formatCount(s.count)}</span>
            `;
            li.addEventListener("mousedown", () => submitSearch(s.query));
            suggestionsList.appendChild(li);
        });
    }

    if (cacheInfo) {
        const isHit = cacheInfo.hit;
        cacheTag.className = "cache-tag " + (isHit ? "hit" : "miss");
        cacheTag.textContent = (isHit ? "● Cache HIT" : "○ Cache MISS") + " — " + cacheInfo.node;
        cacheTag.style.display = "inline-flex";
    }

    if (latency !== undefined) {
        suggestionsMeta.textContent = latency + "ms";
    } else {
        suggestionsMeta.textContent = "cached";
    }

    dropdown.style.display = "block";
}

function hideDropdown() {
    dropdown.style.display = "none";
    cacheTag.style.display = "none";
    selectedIndex = -1;
}

function updateKeyboardSelection(items) {
    items.forEach((item, i) => {
        item.classList.toggle("active", i === selectedIndex);
    });
}

const fetchSuggestions = debounce(async function(prefix) {
    if (!prefix.trim()) {
        hideDropdown();
        return;
    }

    try {
        const res = await fetch(`${API}/suggest?q=${encodeURIComponent(prefix)}`);
        const data = await res.json();
        showDropdown(data.suggestions || [], data.cache, data.latency_ms, prefix);
    } catch (e) {
        hideDropdown();
    }
}, 250);

searchInput.addEventListener("input", (e) => {
    const val = e.target.value;
    searchResult.style.display = "none";
    fetchSuggestions(val);
});

searchInput.addEventListener("keydown", (e) => {
    const items = suggestionsList.querySelectorAll(".suggestion-item");
    if (!items.length) return;

    if (e.key === "ArrowDown") {
        e.preventDefault();
        selectedIndex = Math.min(selectedIndex + 1, items.length - 1);
        updateKeyboardSelection(items);
        if (items[selectedIndex]) {
            searchInput.value = items[selectedIndex].querySelector(".suggestion-text").textContent;
        }
    } else if (e.key === "ArrowUp") {
        e.preventDefault();
        selectedIndex = Math.max(selectedIndex - 1, -1);
        updateKeyboardSelection(items);
        if (selectedIndex >= 0 && items[selectedIndex]) {
            searchInput.value = items[selectedIndex].querySelector(".suggestion-text").textContent;
        }
    } else if (e.key === "Enter") {
        e.preventDefault();
        const query = searchInput.value.trim();
        if (query) submitSearch(query);
    } else if (e.key === "Escape") {
        hideDropdown();
    }
});

searchBtn.addEventListener("click", () => {
    const query = searchInput.value.trim();
    if (query) submitSearch(query);
});

document.addEventListener("click", (e) => {
    if (!e.target.closest("#search-wrapper")) {
        hideDropdown();
    }
});

async function submitSearch(query) {
    hideDropdown();
    searchInput.value = query;

    try {
        const res = await fetch(`${API}/search`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ query })
        });
        const data = await res.json();

        resultQuery.textContent = `"${query}"`;
        resultMessage.textContent = `— ${data.message}`;
        searchResult.style.display = "flex";

        setTimeout(() => { searchResult.style.display = "none"; }, 3000);

        loadStats();
    } catch (e) {
        console.error("Search failed", e);
    }
}

async function loadTrending() {
    try {
        const res = await fetch(`${API}/trending`);
        const data = await res.json();
        const items = data.trending || [];

        trendingList.innerHTML = "";

        if (!items.length) {
            trendingList.innerHTML = `<li class="loading-item">No trending data yet</li>`;
            return;
        }

        items.forEach((item, i) => {
            const li = document.createElement("li");
            li.className = "trending-item";
            li.innerHTML = `
                <span class="trending-rank trending-rank-${i + 1}">${i + 1}</span>
                <span class="trending-query">${item.query}</span>
                <span class="trending-count">${formatCount(item.count)}</span>
            `;
            li.addEventListener("click", () => {
                searchInput.value = item.query;
                fetchSuggestions(item.query);
                searchInput.focus();
            });
            trendingList.appendChild(li);
        });
    } catch (e) {
        trendingList.innerHTML = `<li class="loading-item">Could not load trending</li>`;
    }
}

async function loadStats() {
    try {
        const res = await fetch(`${API}/stats`);
        const data = await res.json();
        const bw = data.batch_writer;
        const ca = data.cache;

        document.getElementById("stat-searches").textContent = formatCount(bw.total_searches_received);
        document.getElementById("stat-db-writes").textContent = formatCount(bw.total_db_writes);
        document.getElementById("stat-reduction").textContent = bw.write_reduction + "%";
        document.getElementById("stat-buffer").textContent = bw.buffer_size;
        document.getElementById("stat-batches").textContent = bw.batches_flushed;
        document.getElementById("stat-cache").textContent = ca.total_cached_prefixes;

        cacheNodes.innerHTML = "";
        const nodes = ca.nodes;
        Object.entries(nodes).forEach(([name, info]) => {
            const div = document.createElement("div");
            div.className = "cache-node";
            div.innerHTML = `
                <div class="node-name">${name}</div>
                <div class="node-size">${info.size}</div>
                <div class="node-label">cached keys</div>
            `;
            cacheNodes.appendChild(div);
        });
    } catch (e) {
        console.error("Stats failed", e);
    }
}

async function debugCache() {
    const prefix = cachePrefixInput.value.trim();
    if (!prefix) return;

    try {
        const res = await fetch(`${API}/cache/debug?prefix=${encodeURIComponent(prefix)}`);
        const data = await res.json();

        const hitLabel = data.hit
            ? `<span class="hit-label">HIT ✓</span>`
            : `<span class="miss-label">MISS ✗</span>`;

        cacheResult.innerHTML = `
            <div><span class="key">Prefix: </span><span class="val">${data.prefix}</span></div>
            <div><span class="key">Assigned Node: </span><span class="val">${data.node}</span></div>
            <div><span class="key">Cache Status: </span>${hitLabel}</div>
        `;
        cacheResult.style.display = "block";

        await loadStats();
    } catch (e) {
        cacheResult.innerHTML = `<div style="color:var(--red)">Error connecting to server</div>`;
        cacheResult.style.display = "block";
    }
}

document.getElementById("refresh-trending").addEventListener("click", loadTrending);
document.getElementById("refresh-stats").addEventListener("click", loadStats);
document.getElementById("debug-btn").addEventListener("click", debugCache);
cachePrefixInput.addEventListener("keydown", (e) => { if (e.key === "Enter") debugCache(); });

document.getElementById("flush-btn").addEventListener("click", async () => {
    try {
        await fetch(`${API}/flush`, { method: "POST" });
        await loadStats();
        await loadTrending();
    } catch (e) {
        console.error("Flush failed", e);
    }
});

trendingList.querySelectorAll(".trending-item").forEach(item => {
    item.addEventListener("click", () => {
        searchInput.value = item.querySelector(".trending-query").textContent;
        searchInput.focus();
    });
});

loadTrending();
loadStats();
setInterval(loadStats, 5000);
setInterval(loadTrending, 30000);
