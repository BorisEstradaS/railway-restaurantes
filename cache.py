import os
import redis
import hashlib

def get_redis_client():
    """
    Supports REDIS_URL (Railway) or individual vars (local).
    """
    redis_url = os.getenv("REDIS_URL")
    if redis_url:
        return redis.from_url(redis_url, decode_responses=True)
    else:
        return redis.Redis(
            host=os.getenv("REDIS_HOST", "localhost"),
            port=int(os.getenv("REDIS_PORT", 6379)),
            decode_responses=True,
        )

# TTL: 6 horas (restaurantes no cambian tan rápido)
CACHE_TTL = 60 * 60 * 6


def _make_key(prompt: str) -> str:
    """Create a deterministic cache key from the prompt."""
    digest = hashlib.md5(prompt.strip().lower().encode()).hexdigest()
    return f"restaurantes:v1:{digest}"


def get_cached_response(prompt: str) -> str | None:
    """Return cached response or None if not found."""
    try:
        r = get_redis_client()
        key = _make_key(prompt)
        value = r.get(key)
        if value:
            print(f"[CACHE] HIT for key: {key[:20]}...")
        return value
    except Exception as e:
        print(f"[CACHE] GET error: {e}")
        return None


def set_cached_response(prompt: str, response: str):
    """Cache a response with TTL."""
    try:
        r = get_redis_client()
        key = _make_key(prompt)
        r.setex(key, CACHE_TTL, response)
        print(f"[CACHE] SET key: {key[:20]}... (TTL: {CACHE_TTL}s)")
    except Exception as e:
        print(f"[CACHE] SET error: {e}")


def invalidate_cache(prompt: str):
    """Remove a specific cached response."""
    try:
        r = get_redis_client()
        key = _make_key(prompt)
        r.delete(key)
    except Exception as e:
        print(f"[CACHE] DELETE error: {e}")
