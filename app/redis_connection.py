from dotenv import load_dotenv
from redis import Redis
import os

load_dotenv()

redis = Redis(
    host=os.getenv("REDIS_HOST"),
    port=int(os.getenv("REDIS_PORT")),
    username=os.getenv("REDIS_USERNAME"),
    password=os.getenv("REDIS_PASSWORD"),
    ssl=True,
    decode_responses=True,
)

print(redis.ping())