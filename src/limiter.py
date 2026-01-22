import redis
import time
import os

class SlidingWindowLimiter:
    def __init__(self):
        #Read from env var, deafault to 'localhost' if not found
        redis_host = os.getenv('REDIS_HOST', 'localhost')

        # Connect ing
        self.redis = redis.Redis(host=redis_host, port=6379, decode_responses=True)
        print(f"Connected to Redis at: {redis_host}")

    def allow_request(self, user_id, limit, window_seconds):
        lua_script = """
        local key = KEYS[1]
        local limit = tonumber(ARGV[1])
        local window = tonumber(ARGV[2])
        local now = tonumber(ARGV[3])

        -- 1. Remove timestamps older than the window
        local clearBefore = now - window
        redis.call('ZREMRANGEBYSCORE', key, 0, clearBefore)

        -- 2. Count how many are left
        local count = redis.call('ZCARD', key)

        -- 3. Check if we have space
        if count < limit then
            redis.call('ZADD', key, now, now)
            redis.call('EXPIRE', key, window)
            return 1 -- Allowed
        else
            return 0 -- Blocked
        end
        """
        
        try:
            now_ts = time.time()
            # Send the script to Redis
            result = self.redis.eval(lua_script, 1, user_id, limit, window_seconds, now_ts)
            return result == 1
        except redis.RedisError as e:
            print(f"Redis Error: {e}")
            return False