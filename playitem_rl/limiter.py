import time 
import math

class RateLimiter:

    def __init__(self, limit: int, window: int):
        self.limit = limit 
        self.window = window
        self.refill_rate = limit / window
        self.buckets = {}

    def check(self, key: str):
        current_time = time.monotonic()

        if key not in self.buckets:
            self.buckets[key] = {
                "tokens" : self.limit,
                "last_updated" : current_time
            }

        bucket = self.buckets[key]

        interval = current_time - bucket["last_updated"]

        new_tokens = interval * self.refill_rate

        bucket["tokens"] = min(
            self.limit, 
            bucket["tokens"] + new_tokens
        )

        bucket["last_updated"] = current_time

        if bucket["tokens"] >= 1:
            bucket["tokens"] -= 1

            return {
                "allowed" : True,
                "remaining" : int(bucket["tokens"]),
                "retry_after" : 0
            }

        retry_after = (1 - bucket["tokens"]) / self.refill_rate

        return {
            "allowed" : False,
            "remaining" : int(bucket["tokens"]),
            "retry_after" : math.ceil(retry_after)
        }