# modules/intelligent_cache.py
import threading
from collections import OrderedDict
from datetime import datetime, timedelta
import pandas as pd

class IntelligentCache:
    def __init__(self, max_size=1000, default_ttl=300):
        self.cache = OrderedDict()
        self.max_size = max_size
        self.default_ttl = default_ttl
        self.lock = threading.RLock()
        self.hits = 0
        self.misses = 0
        
    def get(self, key):
        with self.lock:
            if key in self.cache:
                data, expiry = self.cache[key]
                if datetime.now() < expiry:
                    # Move to end (most recently used)
                    self.cache.move_to_end(key)
                    self.hits += 1
                    return data
                else:
                    # Expired
                    del self.cache[key]
            
            self.misses += 1
            return None
    
    def set(self, key, data, ttl=None):
        with self.lock:
            if ttl is None:
                ttl = self.default_ttl
                
            expiry = datetime.now() + timedelta(seconds=ttl)
            self.cache[key] = (data, expiry)
            self.cache.move_to_end(key)
            
            # Evict if necessary
            if len(self.cache) > self.max_size:
                self.cache.popitem(last=False)
    
    def get_stats(self):
        total = self.hits + self.misses
        hit_rate = self.hits / total if total > 0 else 0
        return {
            'hits': self.hits,
            'misses': self.misses,
            'hit_rate': hit_rate,
            'size': len(self.cache)
        }

# Cache global para o sistema
system_cache = IntelligentCache()