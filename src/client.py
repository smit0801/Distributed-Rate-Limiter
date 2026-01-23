import grpc
import sys
import os
import time

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from protos import limiter_pb2, limiter_pb2_grpc

def run():
    # Connect to the server
    channel = grpc.insecure_channel('localhost:50051')
    stub = limiter_pb2_grpc.RateLimiterStub(channel)

    user_id = "test_user_1"
    limit = 5000
    window = 60

    print(f"Sending requests for {user_id} (Limit: {limit} per {window}s)...")

    for i in range(1, 10):
        response = stub.Allow(limiter_pb2.RateRequest(
            user_id=user_id, 
            limit=limit, 
            window_seconds=window
        ))
        
        status = "✅ ALLOWED" if response.allowed else "❌ BLOCKED"
        print(f"Request {i}: {status}")
        time.sleep(0.1)

if __name__ == '__main__':
    run()