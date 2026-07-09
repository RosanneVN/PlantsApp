from dotenv import load_dotenv
from redis import Redis, RedisError
import os

load_dotenv()

# Conexión cruda a Redis
_raw_redis = Redis(
    host=os.getenv("REDIS_HOST"),
    port=int(os.getenv("REDIS_PORT")),
    username=os.getenv("REDIS_USERNAME"),
    password=os.getenv("REDIS_PASSWORD"),
    ssl=True,
    decode_responses=True,
)


class SafeRedis:
    """
    Wrapper seguro sobre la instancia de Redis.
    
    Evita que la aplicación falle (500 Internal Server Error) si el servidor 
    de Redis está desconectado o tiene problemas de red. En su lugar,
    lanza un warning por consola y permite que el backend funcione
    haciendo consultas directas a la base de datos (Fallback a DB).
    """
    def __init__(self, r: Redis):
        self._r = r

    def get(self, key, *args, **kwargs):
        try:
            return self._r.get(key, *args, **kwargs)
        except RedisError as e:
            print(f"⚠️ Redis GET Warning: {e}. Fallback to DB.")
            return None

    def setex(self, name, time, value, *args, **kwargs):
        try:
            return self._r.setex(name, time, value, *args, **kwargs)
        except RedisError as e:
            print(f"⚠️ Redis SETEX Warning: {e}.")
            return None

    def delete(self, *names):
        try:
            return self._r.delete(*names)
        except RedisError as e:
            print(f"⚠️ Redis DELETE Warning: {e}.")
            return None

    def scan_iter(self, match=None, count=None, *args, **kwargs):
        try:
            return list(self._r.scan_iter(match=match, count=count, *args, **kwargs))
        except Exception as e:
            print(f"⚠️ Redis SCAN_ITER Warning: {e}.")
            return []


# Exportamos el wrapper seguro bajo el mismo nombre 'redis'
# para que no haya que cambiar código en ningún otro archivo de la app.
redis = SafeRedis(_raw_redis)