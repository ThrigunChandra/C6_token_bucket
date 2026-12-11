from contextlib import asynccontextmanager
from redis_client import redis_client

import time 

from fastapi import FastAPI, Request

@asynccontextmanager
async def lifespan(app: FastAPI):
    try: 
        await redis_client.ping()
        print("Connected to Redis !")
        yield
    finally:
        await redis_client.aclose()

app = FastAPI(lifespan=lifespan)

CREATE_BUCKET_SCRIPT = """
    local bucket_key = KEYS[1]
    local capacity = ARGV[1]
    local now = ARGV[2]

    if redis.call("EXISTS", bucket_key) == 0 then 
        redis.call(
                "HSET", bucket_key,
                "tokens", capacity,
                "last_refill", now
        )
        return 1
    end
    return 0
"""

@app.get("/ping")
async def ping(request: Request):
    client_ip = request.client.host if request.client else "unknown"
    bucket_key=f"learning:bucket:{client_ip}"

    created = await redis_client.eval(
        CREATE_BUCKET_SCRIPT,
        1,
        bucket_key,
        5, 
        time.time()
    )

    bucket = await redis_client.hgetall(bucket_key)

    return {
        "message" : "pong",
        "created": created == 1,
        "bucket": bucket
        }