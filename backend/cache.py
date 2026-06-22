import hashlib
import bisect

class ConsistentHashRing:
    def __init__(self, nodes, virtual_nodes=50):
        self.virtual_nodes = virtual_nodes
        self.ring = {}
        self.sorted_keys = []
        self.node_caches = {}

        for node in nodes:
            self.add_node(node)

    def add_node(self, node):
        self.node_caches[node] = {}
        for i in range(self.virtual_nodes):
            key = self._hash(f"{node}:{i}")
            self.ring[key] = node
            bisect.insort(self.sorted_keys, key)

    def _hash(self, value):
        return int(hashlib.md5(value.encode()).hexdigest(), 16)

    def get_node(self, key):
        if not self.ring:
            return None
        hashed = self._hash(key)
        idx = bisect.bisect(self.sorted_keys, hashed) % len(self.sorted_keys)
        ring_key = self.sorted_keys[idx]
        return self.ring[ring_key]

    def get(self, prefix):
        node = self.get_node(prefix)
        cache = self.node_caches[node]
        if prefix in cache:
            return node, True, cache[prefix]
        return node, False, None

    def set(self, prefix, value):
        node = self.get_node(prefix)
        self.node_caches[node][prefix] = value

    def invalidate(self, prefix):
        node = self.get_node(prefix)
        if prefix in self.node_caches[node]:
            del self.node_caches[node][prefix]

    def invalidate_all(self):
        for node in self.node_caches:
            self.node_caches[node] = {}

    def get_ring_info(self):
        info = {}
        for node, cache in self.node_caches.items():
            info[node] = {"cached_keys": list(cache.keys()), "size": len(cache)}
        return info

cache_ring = ConsistentHashRing(["Node-1", "Node-2", "Node-3"])
