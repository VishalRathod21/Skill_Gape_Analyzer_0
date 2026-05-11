import json
import time
import os
from typing import Any, Dict, Optional, List
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
import hashlib
from functools import wraps

from config import config


@dataclass
class CacheEntry:
    """Cache entry with metadata"""
    key: str
    value: Any
    timestamp: float
    expiry_hours: int
    access_count: int = 0
    last_accessed: float = 0
    
    def is_expired(self) -> bool:
        """Check if cache entry is expired"""
        expiry_time = self.timestamp + (self.expiry_hours * 3600)
        return time.time() > expiry_time
    
    def update_access(self):
        """Update access statistics"""
        self.access_count += 1
        self.last_accessed = time.time()


class MemoryCache:
    """In-memory cache with LRU eviction"""
    
    def __init__(self, max_size: int = 1000):
        self.max_size = max_size
        self.cache: Dict[str, CacheEntry] = {}
        self.access_order: List[str] = []
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache"""
        if key not in self.cache:
            return None
        
        entry = self.cache[key]
        if entry.is_expired():
            self.remove(key)
            return None
        
        entry.update_access()
        self._update_access_order(key)
        return entry.value
    
    def set(self, key: str, value: Any, expiry_hours: int = 24):
        """Set value in cache"""
        # Remove existing entry if present
        if key in self.cache:
            self.remove(key)
        
        # Evict oldest entries if cache is full
        while len(self.cache) >= self.max_size:
            oldest_key = self.access_order[0]
            self.remove(oldest_key)
        
        # Add new entry
        entry = CacheEntry(
            key=key,
            value=value,
            timestamp=time.time(),
            expiry_hours=expiry_hours,
            last_accessed=time.time()
        )
        self.cache[key] = entry
        self.access_order.append(key)
    
    def remove(self, key: str):
        """Remove entry from cache"""
        if key in self.cache:
            del self.cache[key]
            if key in self.access_order:
                self.access_order.remove(key)
    
    def clear(self):
        """Clear all cache entries"""
        self.cache.clear()
        self.access_order.clear()
    
    def cleanup_expired(self):
        """Remove expired entries"""
        expired_keys = [
            key for key, entry in self.cache.items()
            if entry.is_expired()
        ]
        for key in expired_keys:
            self.remove(key)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        return {
            "size": len(self.cache),
            "max_size": self.max_size,
            "hit_rate": self._calculate_hit_rate(),
            "memory_usage": self._estimate_memory_usage()
        }
    
    def _update_access_order(self, key: str):
        """Update LRU access order"""
        if key in self.access_order:
            self.access_order.remove(key)
        self.access_order.append(key)
    
    def _calculate_hit_rate(self) -> float:
        """Calculate cache hit rate"""
        total_access = sum(entry.access_count for entry in self.cache.values())
        if total_access == 0:
            return 0.0
        hits = sum(entry.access_count - 1 for entry in self.cache.values() if entry.access_count > 1)
        return (hits / total_access) * 100 if total_access > 0 else 0.0
    
    def _estimate_memory_usage(self) -> int:
        """Estimate memory usage in bytes"""
        return len(json.dumps({k: asdict(v) for k, v in self.cache.items()}))


class FileCache:
    """File-based persistent cache"""
    
    def __init__(self, cache_dir: str = "cache"):
        self.cache_dir = cache_dir
        self._ensure_cache_dir()
    
    def _ensure_cache_dir(self):
        """Ensure cache directory exists"""
        if not os.path.exists(self.cache_dir):
            os.makedirs(self.cache_dir)
    
    def _get_cache_file(self, key: str) -> str:
        """Get cache file path for key"""
        # Use hash to avoid filesystem issues
        safe_key = hashlib.md5(key.encode()).hexdigest()
        return os.path.join(self.cache_dir, f"{safe_key}.json")
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from file cache"""
        cache_file = self._get_cache_file(key)
        
        if not os.path.exists(cache_file):
            return None
        
        try:
            with open(cache_file, 'r') as f:
                data = json.load(f)
            
            entry = CacheEntry(**data)
            if entry.is_expired():
                self.remove(key)
                return None
            
            entry.update_access()
            self._save_entry(key, entry)
            return entry.value
            
        except Exception:
            self.remove(key)
            return None
    
    def set(self, key: str, value: Any, expiry_hours: int = 24):
        """Set value in file cache"""
        entry = CacheEntry(
            key=key,
            value=value,
            timestamp=time.time(),
            expiry_hours=expiry_hours,
            last_accessed=time.time()
        )
        self._save_entry(key, entry)
    
    def remove(self, key: str):
        """Remove entry from cache"""
        cache_file = self._get_cache_file(key)
        if os.path.exists(cache_file):
            os.remove(cache_file)
    
    def clear(self):
        """Clear all cache entries"""
        if os.path.exists(self.cache_dir):
            for filename in os.listdir(self.cache_dir):
                file_path = os.path.join(self.cache_dir, filename)
                if os.path.isfile(file_path):
                    os.remove(file_path)
    
    def cleanup_expired(self):
        """Remove expired entries"""
        if not os.path.exists(self.cache_dir):
            return
        
        for filename in os.listdir(self.cache_dir):
            file_path = os.path.join(self.cache_dir, filename)
            if os.path.isfile(file_path):
                try:
                    with open(file_path, 'r') as f:
                        data = json.load(f)
                    
                    entry = CacheEntry(**data)
                    if entry.is_expired():
                        os.remove(file_path)
                except Exception:
                    os.remove(file_path)
    
    def _save_entry(self, key: str, entry: CacheEntry):
        """Save cache entry to file"""
        cache_file = self._get_cache_file(key)
        try:
            with open(cache_file, 'w') as f:
                json.dump(asdict(entry), f)
        except Exception:
            pass  # Fail silently for cache operations


class CacheManager:
    """Main cache manager combining memory and file caches"""
    
    def __init__(self):
        self.memory_cache = MemoryCache(max_size=500)
        self.file_cache = FileCache()
        self.enabled = config.is_feature_enabled("caching")
        
        # Periodic cleanup
        self._last_cleanup = time.time()
        self.cleanup_interval = 3600  # 1 hour
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache (memory first, then file)"""
        if not self.enabled:
            return None
        
        # Try memory cache first
        value = self.memory_cache.get(key)
        if value is not None:
            return value
        
        # Try file cache
        value = self.file_cache.get(key)
        if value is not None:
            # Store in memory cache for faster access
            self.memory_cache.set(key, value)
            return value
        
        return None
    
    def set(self, key: str, value: Any, expiry_hours: int = 24, persist: bool = False):
        """Set value in cache"""
        if not self.enabled:
            return
        
        # Always store in memory cache
        self.memory_cache.set(key, value, expiry_hours)
        
        # Store in file cache if persistence is requested
        if persist:
            self.file_cache.set(key, value, expiry_hours)
    
    def remove(self, key: str):
        """Remove entry from all caches"""
        self.memory_cache.remove(key)
        self.file_cache.remove(key)
    
    def clear(self):
        """Clear all caches"""
        self.memory_cache.clear()
        self.file_cache.clear()
    
    def cleanup_expired(self):
        """Cleanup expired entries"""
        current_time = time.time()
        if current_time - self._last_cleanup > self.cleanup_interval:
            self.memory_cache.cleanup_expired()
            self.file_cache.cleanup_expired()
            self._last_cleanup = current_time
    
    def get_stats(self) -> Dict[str, Any]:
        """Get comprehensive cache statistics"""
        return {
            "enabled": self.enabled,
            "memory_cache": self.memory_cache.get_stats(),
            "file_cache_size": self._get_file_cache_size()
        }
    
    def _get_file_cache_size(self) -> int:
        """Get file cache size in bytes"""
        total_size = 0
        if os.path.exists(self.file_cache.cache_dir):
            for filename in os.listdir(self.file_cache.cache_dir):
                file_path = os.path.join(self.file_cache.cache_dir, filename)
                if os.path.isfile(file_path):
                    total_size += os.path.getsize(file_path)
        return total_size


def cache_key(*args, **kwargs) -> str:
    """Generate cache key from function arguments"""
    key_data = {
        "args": args,
        "kwargs": sorted(kwargs.items())
    }
    return hashlib.md5(json.dumps(key_data, sort_keys=True).encode()).hexdigest()


def cached(expiry_hours: int = 24, persist: bool = False):
    """Decorator for caching function results"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            if not cache_manager.enabled:
                return func(*args, **kwargs)
            
            # Generate cache key
            key = f"{func.__name__}:{cache_key(*args, **kwargs)}"
            
            # Try to get from cache
            result = cache_manager.get(key)
            if result is not None:
                return result
            
            # Execute function and cache result
            result = func(*args, **kwargs)
            cache_manager.set(key, result, expiry_hours, persist)
            
            return result
        return wrapper
    return decorator


def invalidate_cache_pattern(pattern: str):
    """Invalidate cache entries matching pattern"""
    if not cache_manager.enabled:
        return
    
    # Remove from memory cache
    keys_to_remove = [key for key in cache_manager.memory_cache.cache.keys() if pattern in key]
    for key in keys_to_remove:
        cache_manager.memory_cache.remove(key)
    
    # Remove from file cache (simplified - would need directory listing for full implementation)
    # For now, just clear file cache if pattern matches
    if "*" in pattern or "?" in pattern:
        cache_manager.file_cache.clear()


# Global cache manager instance
cache_manager = CacheManager()


# Cache utilities for specific use cases
class AnalysisCache:
    """Specialized cache for analysis results"""
    
    @staticmethod
    def get_analysis_key(skills: List[str], role_name: str = None) -> str:
        """Generate cache key for analysis results"""
        skills_str = ",".join(sorted(skills))
        return f"analysis:{hashlib.md5(f'{skills_str}:{role_name or "all"}'.encode()).hexdigest()}"
    
    @staticmethod
    def get_cached_analysis(skills: List[str], role_name: str = None) -> Optional[Dict]:
        """Get cached analysis results"""
        key = AnalysisCache.get_analysis_key(skills, role_name)
        return cache_manager.get(key)
    
    @staticmethod
    def cache_analysis(skills: List[str], role_name: str, result: Dict, persist: bool = True):
        """Cache analysis results"""
        key = AnalysisCache.get_analysis_key(skills, role_name)
        cache_manager.set(key, result, expiry_hours=48, persist=persist)
    
    @staticmethod
    def invalidate_analysis_cache():
        """Invalidate all analysis cache entries"""
        invalidate_cache_pattern("analysis:")


class SkillCache:
    """Specialized cache for skill data"""
    
    @staticmethod
    def get_skills_by_category_key(category: str) -> str:
        """Generate cache key for skills by category"""
        return f"skills_by_category:{category}"
    
    @staticmethod
    def get_cached_skills_by_category(category: str) -> Optional[List]:
        """Get cached skills by category"""
        key = SkillCache.get_skills_by_category_key(category)
        return cache_manager.get(key)
    
    @staticmethod
    def cache_skills_by_category(category: str, skills: List):
        """Cache skills by category"""
        key = SkillCache.get_skills_by_category_key(category)
        cache_manager.set(key, skills, expiry_hours=168, persist=True)  # 1 week
    
    @staticmethod
    def get_skill_suggestions_key(partial: str) -> str:
        """Generate cache key for skill suggestions"""
        return f"skill_suggestions:{partial.lower()}"
    
    @staticmethod
    def get_cached_skill_suggestions(partial: str) -> Optional[List]:
        """Get cached skill suggestions"""
        key = SkillCache.get_skill_suggestions_key(partial)
        return cache_manager.get(key)
    
    @staticmethod
    def cache_skill_suggestions(partial: str, suggestions: List):
        """Cache skill suggestions"""
        key = SkillCache.get_skill_suggestions_key(partial)
        cache_manager.set(key, suggestions, expiry_hours=24)


# Performance monitoring
class CacheMonitor:
    """Monitor cache performance and provide insights"""
    
    def __init__(self):
        self.stats_history = []
        self.max_history = 100
    
    def record_stats(self):
        """Record current cache statistics"""
        stats = cache_manager.get_stats()
        stats["timestamp"] = time.time()
        self.stats_history.append(stats)
        
        # Limit history size
        if len(self.stats_history) > self.max_history:
            self.stats_history = self.stats_history[-self.max_history:]
    
    def get_performance_report(self) -> Dict[str, Any]:
        """Generate performance report"""
        if not self.stats_history:
            return {"message": "No data available"}
        
        latest_stats = self.stats_history[-1]
        
        # Calculate trends
        if len(self.stats_history) > 1:
            previous_stats = self.stats_history[-2]
            hit_rate_trend = latest_stats["memory_cache"]["hit_rate"] - previous_stats["memory_cache"]["hit_rate"]
            size_trend = latest_stats["memory_cache"]["size"] - previous_stats["memory_cache"]["size"]
        else:
            hit_rate_trend = 0
            size_trend = 0
        
        return {
            "current_stats": latest_stats,
            "hit_rate_trend": hit_rate_trend,
            "size_trend": size_trend,
            "recommendations": self._generate_recommendations(latest_stats)
        }
    
    def _generate_recommendations(self, stats: Dict[str, Any]) -> List[str]:
        """Generate performance recommendations"""
        recommendations = []
        
        if not stats["enabled"]:
            recommendations.append("Enable caching for better performance")
            return recommendations
        
        memory_stats = stats["memory_cache"]
        
        if memory_stats["hit_rate"] < 50:
            recommendations.append("Low hit rate - consider increasing cache size or expiry time")
        
        if memory_stats["size"] > memory_stats["max_size"] * 0.9:
            recommendations.append("Cache near capacity - consider increasing max_size")
        
        if memory_stats["memory_usage"] > 50 * 1024 * 1024:  # 50MB
            recommendations.append("High memory usage - consider reducing cache size or expiry time")
        
        return recommendations


# Global cache monitor
cache_monitor = CacheMonitor()


# Auto-cleanup on import
def cleanup_on_startup():
    """Perform cache cleanup on application startup"""
    cache_manager.cleanup_expired()


# Initialize cache system
cleanup_on_startup()
