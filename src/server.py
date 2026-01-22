import grpc
from concurrent import futures
import time
import sys
import os

# Fix path so we can import the generated proto files
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from protos import limiter_pb2, limiter_pb2_grpc
from src.limiter import SlidingWindowLimiter

class RateLimiterService(limiter_pb2_grpc.RateLimiterServicer):
    def __init__(self):
        self.limiter = SlidingWindowLimiter()

    def Allow(self, request, context):
        is_allowed = self.limiter.allow_request(
            request.user_id, 
            request.limit, 
            request.window_seconds
        )
        return limiter_pb2.RateResponse(allowed=is_allowed)

def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    limiter_pb2_grpc.add_RateLimiterServicer_to_server(RateLimiterService(), server)
    server.add_insecure_port('[::]:50051')
    print("🚀 Server started on port 50051")
    server.start()
    server.wait_for_termination()

if __name__ == '__main__':
    serve()