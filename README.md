# Distributed Rate Limiter Service

![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)
![gRPC](https://img.shields.io/badge/gRPC-High%20Performance-red.svg)
![Redis](https://img.shields.io/badge/Redis-Lua%20Scripts-red.svg)
![Nginx](https://img.shields.io/badge/Nginx-Load%20Balancer-green.svg)
![Docker](https://img.shields.io/badge/Docker-Compose-blue.svg)

A **high-performance, distributed rate limiting service** designed to handle concurrent traffic with strict correctness guarantees. The system is built using **Python (gRPC)** for low-latency RPCs, **Redis + Lua** for atomic coordination, and **Nginx** as a connection-efficient load balancer.

This project focuses on **performance engineering, concurrency safety, and system scalability**, rather than just functionality.

---

##  System Architecture

The service follows a stateless microservice design, allowing horizontal scaling behind a single entry point.

**Request flow:**

```
Client
  → Nginx (HTTP/2, gRPC)
      → Rate Limiter Service (replicated)
          → Redis (atomic Lua execution)
```

### Key Components

* **Nginx (Load Balancer)**
  Acts as the external entry point for all gRPC traffic. Uses HTTP/2 and upstream keepalive connections to efficiently multiplex requests across backend replicas.

* **Rate Limiter Service (Python / gRPC)**
  Stateless workers that validate requests against rate limits. Each instance can be replicated independently, enabling horizontal scaling.

* **Redis (Coordination Layer)**
  Stores request timestamps using Sorted Sets (ZSETs). Redis serves as the single source of truth for rate limit state.

* **Lua Scripts**
  Implements the Sliding Window Log algorithm atomically inside Redis, guaranteeing correctness under high concurrency and eliminating race conditions.

---

## Features

* **Distributed & Stateless**
  All rate limiter instances are stateless, allowing safe replication behind a load balancer.

* **Strong Concurrency Guarantees**
  Atomic Lua scripts ensure that concurrent requests (even within the same millisecond) are counted accurately.

* **Low-Latency RPCs**
  Uses **gRPC + Protocol Buffers** for efficient binary serialization and persistent HTTP/2 connections.

* **Connection-Efficient Load Balancing**
  Nginx upstream keepalive minimizes TCP and HTTP/2 handshake overhead between the proxy and backend services.

---

## Performance 

Performance was measured using **k6 gRPC load tests** against a locally deployed Docker Compose cluster consisting of:


* 1× Nginx
* 3× Rate Limiter replicas
* 1× Redis instance

### Latest Benchmark Results

**Test configuration:**
3 seperate test scripts are  available namely(load_test.js , load_test2.js and stress_test.py)
The following results are from load_test2.js

* 100 Virtual Users (VUs)
* 15 seconds sustained load
* gRPC over HTTP/2

| Metric          | Result                  |
| --------------- | ----------------------- |
| Throughput      | **~1,560 requests/sec** |
| Average latency | ~54 ms                  |
| p95 latency     | **~71 ms**              |
| Success rate    | **100%**                |

All latency thresholds passed (`p95 < 100ms`).
<img width="1581" height="1544" alt="image" src="https://github.com/user-attachments/assets/d7f9ac99-cc9c-41bc-a6f8-ab43650cfcb9" />


---

##  Performance Analysis & Bottlenecks

Load testing revealed a clear **saturation point** in the system.

* Throughput scales linearly up to ~1.5k RPS.
* Beyond this point, throughput plateaus while tail latency increases sharply.
* Minimum latency remains low (~3–6 ms), indicating fast Redis execution and minimal network overhead.

### Root Cause

The primary bottleneck is **CPU-bound execution inside Python gRPC workers**, driven by:

* Thread pool contention
* The Python Global Interpreter Lock (GIL)

Once workers are saturated, additional requests spend time **queued**, increasing p95 latency without increasing throughput (consistent with Little’s Law).

### Key Insight

> The system is **capacity-bound**, not inefficient.

Horizontal scaling (adding replicas) is the correct strategy rather than increasing per-instance concurrency.

---

## Scaling Strategy

* **Horizontal Scaling**
  Increase the number of stateless gRPC workers behind Nginx to scale throughput linearly.

* **Connection Reuse**
  Nginx upstream keepalive enables persistent backend connections, reducing latency under load.

* **Future Improvements**

  * Replace thread-based gRPC server with `grpc.aio` (async)
  * Use async Redis clients to reduce blocking
  * Migrate performance-critical paths to Go or Rust for higher single-core throughput

---

## 🛠️ Setup & Usage

### Prerequisites

* Docker & Docker Compose
* Python 3.9+ (for local testing)

### Start the Cluster

```bash
docker-compose up --build
```

### Run Load Tests

```bash
k6 run load_test2.js
k6 run load_test.js
python stress_test.py
```

---

##  Conclusion

This project demonstrates:

* Practical distributed systems design
* Correctness under concurrency using atomic operations
* Performance analysis under load
* Clear identification of system bottlenecks and scaling strategies

It is intentionally designed to surface real-world tradeoffs between **latency, throughput, and concurrency**.
