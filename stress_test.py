import grpc
import time
import sys
import os
from concurrent import futures
import threading

# Import your proto
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), 'protos')))
import limiter_pb2
import limiter_pb2_grpc

# CONFIGURATION
CONCURRENT_THREADS = 200   # How many users sending requests at once
TOTAL_REQUESTS = 10000    # Total requests to send
SERVER_ADDRESS = 'localhost:50051'

success_count = 0
lock = threading.Lock()

def send_requests(worker_id):
    global success_count
    
    # Each thread gets its own connection
    channel = grpc.insecure_channel(SERVER_ADDRESS)
    stub = limiter_pb2_grpc.RateLimiterStub(channel)
    
    # We use a distinct user_id per thread so they don't block each other 
    # (Checking strictly throughput, not just logic)
    user_id = f"user_{worker_id}" 
    
    for _ in range(TOTAL_REQUESTS // CONCURRENT_THREADS):
        try:
            stub.Allow(limiter_pb2.RateRequest(
                user_id=user_id, 
                limit=1000,      # High limit so we don't get blocked immediately
                window_seconds=60
            ))
            with lock:
                success_count += 1
        except grpc.RpcError as e:
            print(f"RPC Error: {e}")

def run_stress_test():
    print(f" Starting Stress Test: {TOTAL_REQUESTS} requests with {CONCURRENT_THREADS} threads...")
    
    start_time = time.time()
    
    with futures.ThreadPoolExecutor(max_workers=CONCURRENT_THREADS) as executor:
        # Launch threads
        tasks = [executor.submit(send_requests, i) for i in range(CONCURRENT_THREADS)]
        futures.wait(tasks)
        
    end_time = time.time()
    duration = end_time - start_time
    rps = TOTAL_REQUESTS / duration
    
    print("\n" + "="*30)
    print(f" Completed in {duration:.2f} seconds")
    print(f" Throughput: {rps:.2f} Requests Per Second")
    print("="*30)

if __name__ == '__main__':
    run_stress_test()