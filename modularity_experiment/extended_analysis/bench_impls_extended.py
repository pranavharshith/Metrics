# bench_impls_extended.py - Extended benchmark implementations with concurrency, memory, and CPU profiling
import importlib
import time
import cProfile
import pstats
import io
from multiprocessing import Process, Pipe
from concurrent.futures import ThreadPoolExecutor, as_completed
import psutil
import os
import statistics

# --- monolith ---
def monolith_work(x):
    # Much heavier memory-intensive operation
    data = []
    for i in range(50000):  # Create 50K elements
        data.append(i * 2)
    result = x + 1
    # Force memory usage
    if x % 10 == 0:  # More frequent computation
        _ = sum(data[:10000])  # Sum first 10K elements
    return result

# --- import_call ---
def import_call_work(x):
    # Much heavier memory-intensive operation
    data = []
    for i in range(50000):  # Create 50K elements
        data.append(i * 3)
    result = x + 1
    # Force memory usage
    if x % 10 == 0:  # More frequent computation
        _ = sum(data[:10000])  # Sum first 10K elements
    return result

# --- dynamic_import ---
def dynamic_import_work(x):
    # Much heavier memory-intensive operation
    data = []
    for i in range(50000):  # Create 50K elements
        data.append(i * 4)
    result = x + 1
    # Force memory usage
    if x % 10 == 0:  # More frequent computation
        _ = sum(data[:10000])  # Sum first 10K elements
    return result

# --- ipc_process ---
def _ipc_worker(conn):
    while True:
        msg = conn.recv()
        if msg == "EXIT":
            break
        tag, val = msg
        if tag == "CALL":
            conn.send(val + 1)
    conn.close()

class IPCProc:
    def __init__(self):
        self.parent_conn, self.child_conn = Pipe()
        self.p = Process(target=_ipc_worker, args=(self.child_conn,), daemon=True)
        self.p.start()

    def call(self, x):
        self.parent_conn.send(("CALL", x))
        return self.parent_conn.recv()

    def close(self):
        try:
            self.parent_conn.send("EXIT")
        except:
            pass
        self.p.join(timeout=1)

# --- measurement helpers ---
def process_rss_mb():
    p = psutil.Process(os.getpid())
    return p.memory_info().rss / (1024*1024)

def cpu_time():
    return time.process_time()

def measure_basic(fn, iterations=100000):
    # warmup
    for _ in range(100):
        fn(1)
    t0 = time.perf_counter()
    for i in range(iterations):
        fn(i)
    t1 = time.perf_counter()
    total = t1 - t0
    return total, total / iterations

def measure_with_profiling(fn, iterations=100000, profile_cpu=True):
    """Enhanced measurement with memory and CPU profiling"""
    # Use more iterations for better memory measurement
    iterations = max(iterations, 1000000)  # Minimum 1M iterations for measurable memory differences

    # Memory profiling with multiple samples for accuracy
    mem_before = process_rss_mb()

    # CPU profiling setup
    pr = cProfile.Profile() if profile_cpu else None
    cpu_start = time.process_time() if profile_cpu else 0

    # warmup
    for _ in range(1000):  # More warmup iterations
        fn(1)

    # Start profiling if enabled
    if pr:
        pr.enable()

    t0 = time.perf_counter()
    for i in range(iterations):
        fn(i)
    t1 = time.perf_counter()

    # Stop profiling
    if pr:
        pr.disable()

    # Multiple memory samples for accuracy
    mem_samples = []
    for _ in range(5):
        mem_samples.append(process_rss_mb())

    mem_after = max(mem_samples)  # Use peak memory usage
    cpu_end = time.process_time() if profile_cpu else 0

    # Calculate metrics
    total_time = t1 - t0
    avg_time = total_time / iterations
    delta_mem = mem_after - mem_before
    cpu_total = cpu_end - cpu_start if profile_cpu else 0

    return {
        'total_time': total_time,
        'avg_time': avg_time,
        'iterations': iterations,
        'mem_before': mem_before,
        'mem_after': mem_after,
        'mem_delta': delta_mem,
        'cpu_time': cpu_total
    }

def run_concurrency_test(fn, concurrency_level, calls_per_thread=1000):
    """Run function with specified concurrency level"""
    def worker():
        results = []
        for i in range(calls_per_thread):
            start_time = time.perf_counter()
            result = fn(i)
            end_time = time.perf_counter()
            results.append(end_time - start_time)
        return results

    mem_before = process_rss_mb()

    start_time = time.perf_counter()
    with ThreadPoolExecutor(max_workers=concurrency_level) as executor:
        futures = [executor.submit(worker) for _ in range(concurrency_level)]
        all_results = []
        for future in as_completed(futures):
            all_results.extend(future.result())

    end_time = time.perf_counter()
    mem_after = process_rss_mb()

    total_time = end_time - start_time
    total_calls = len(all_results)
    avg_time = sum(all_results) / total_calls if all_results else 0

    return {
        'concurrency': concurrency_level,
        'total_time': total_time,
        'total_calls': total_calls,
        'avg_time': avg_time,
        'throughput': total_calls / total_time if total_time > 0 else 0,
        'mem_before': mem_before,
        'mem_after': mem_after,
        'mem_delta': mem_after - mem_before,
        'latencies': all_results
    }

def run_statistical_analysis(data_points):
    """Calculate statistical measures for a list of measurements"""
    if not data_points:
        return {
            'mean': 0,
            'median': 0,
            'std_dev': 0,
            'variance': 0,
            'min': 0,
            'max': 0,
            'count': 0
        }

    return {
        'mean': statistics.mean(data_points),
        'median': statistics.median(data_points),
        'std_dev': statistics.stdev(data_points) if len(data_points) > 1 else 0,
        'variance': statistics.variance(data_points) if len(data_points) > 1 else 0,
        'min': min(data_points),
        'max': max(data_points),
        'count': len(data_points)
    }
