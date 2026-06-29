import json
from functools import wraps
from app.redis_connection import redis

def cache_response(key: str, ttl: int = 86400):
    """
    Decorador que cachea la respuesta de una función en Redis.
    - key: prefijo para la clave de Redis
    - ttl: tiempo de vida en segundos (default 86400 = 24h)
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Construir la clave única (incluye argumentos)
            cache_key = f"{key}:{json.dumps(args, sort_keys=True)}:{json.dumps(kwargs, sort_keys=True)}"

            # Intentar obtener del caché
            cached = redis.get(cache_key)
            if cached:
                return json.loads(cached)

            # Si no está, ejecutar la función original
            result = func(*args, **kwargs)

            # Guardar en caché con el TTL
            redis.setex(cache_key, ttl, json.dumps(result))

            return result
        return wrapper
    return decorator

def invalidate_cache(key: str):
    # Busca y elimina todas las keys con ese prefijo
    for k in redis.scan_iter(f"{key}:*"):
        redis.delete(k)