from datetime import datetime, timezone

from app.core.cache.cache_manager import cache_get, cache_set

REVOKED_ACCESS_PREFIX = "revoked:access:"
REVOKED_REFRESH_PREFIX = "revoked:refresh:"
REFRESH_USED_PREFIX = "refresh_used:"


async def revoke_access_token(jti: str, exp: int) -> None:
    ttl = max(1, exp - int(datetime.now(timezone.utc).timestamp()))
    await cache_set(REVOKED_ACCESS_PREFIX + jti, "1", ttl_seconds=ttl)


async def revoke_refresh_token(jti: str, exp: int) -> None:
    ttl = max(1, exp - int(datetime.now(timezone.utc).timestamp()))
    await cache_set(REVOKED_REFRESH_PREFIX + jti, "1", ttl_seconds=ttl)


async def is_access_revoked(jti: str) -> bool:
    return await cache_get(REVOKED_ACCESS_PREFIX + jti) is not None


async def mark_refresh_used(jti: str, exp: int) -> None:
    ttl = max(1, exp - int(datetime.now(timezone.utc).timestamp()))
    await cache_set(REFRESH_USED_PREFIX + jti, "1", ttl_seconds=ttl)


async def is_refresh_used_or_revoked(jti: str) -> bool:
    used = await cache_get(REFRESH_USED_PREFIX + jti)
    revoked = await cache_get(REVOKED_REFRESH_PREFIX + jti)
    return used is not None or revoked is not None
