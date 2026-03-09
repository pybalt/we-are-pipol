import hashlib
import json
from typing import Any

from cachetools import TTLCache

from app.core.cache.redis_client import get_redis

LOCAL_TTL = 300
LOCAL_MAXSIZE = 500
_local: TTLCache = TTLCache(maxsize=LOCAL_MAXSIZE, ttl=LOCAL_TTL)


def _serialize(value: Any) -> str:
    return json.dumps(value, default=str)


def _deserialize(s: str) -> Any:
    return json.loads(s)


async def cache_get(key: str) -> Any | None:
    try:
        hit = _local.get(key)
        if hit is not None:
            return hit
    except KeyError:
        pass
    redis = await get_redis()
    if redis is None:
        return None
    try:
        raw = await redis.get(key)
        if raw is None:
            return None
        val = _deserialize(raw)
        try:
            _local[key] = val
        except ValueError:
            pass
        return val
    except Exception:
        return None


async def cache_set(key: str, value: Any, ttl_seconds: int = 300) -> None:
    try:
        _local[key] = value
    except ValueError:
        pass
    redis = await get_redis()
    if redis is None:
        return
    try:
        await redis.setex(key, ttl_seconds, _serialize(value))
    except Exception:
        pass


def cache_key(*parts: str | int | None) -> str:
    return ":".join(str(p) for p in parts if p is not None)


def cache_key_hash(prefix: str, *parts: str) -> str:
    h = hashlib.sha256("|".join(parts).encode()).hexdigest()[:16]
    return f"{prefix}:{h}"
