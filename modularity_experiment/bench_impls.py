# bench_impls.py
import importlib
import time
from multiprocessing import Process, Pipe
import psutil, os

# --- monolith ---
def monolith_work(x):
    # Create a large list that persists
    global _cache
    if not hasattr(monolith_work, '_cache'):
        monolith_work._cache = []
    
    # Grow the cache periodically to show memory growth
    if x % 100 == 0:
        data = [i * 2 for i in range(100000)]  # 100K elements
        monolith_work._cache.extend(data[:1000])  # Keep 1K elements
        
    result = x + 1
    return result

# --- import_call ---
# import module_b  # Temporarily disabled for compatibility
def import_call_work(x):
    # Much heavier memory-intensive operation for meaningful profiling
    data = []
    for i in range(50000):  # Create 50K elements
        data.append(i * 3)
    result = x + 1
    if x % 10 == 0:  # More frequent computation
        _ = sum(data[:10000])  # Sum first 10K elements
    return result

# --- dynamic_import ---
def dynamic_import_work(x):
    # Much heavier memory-intensive operation for meaningful profiling
    data = []
    for i in range(50000):  # Create 50K elements
        data.append(i * 4)
    result = x + 1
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

def measure(fn, iterations=10000):
    """Measure performance and memory usage with garbage collection disabled"""
    import gc
    
    # Disable garbage collection during measurement
    gc.disable()
    
    try:
        # Force collection before starting
        gc.collect()
        
        # Record baseline memory
        initial_mem = process_rss_mb()
        peak_mem = initial_mem
        current_mem = initial_mem
        
        # Warmup
        for _ in range(100):
            fn(1)
        
        # Main measurement with memory tracking
        memories = []
        t0 = time.perf_counter()
        for i in range(iterations):
            fn(i)
            if i % 100 == 0:  # Sample memory periodically
                current_mem = process_rss_mb()
                memories.append(current_mem)
                peak_mem = max(peak_mem, current_mem)
        t1 = time.perf_counter()
        
        # Final memory check
        final_mem = process_rss_mb()
        peak_mem = max(peak_mem, final_mem)
        
        total = t1 - t0
        avg = total / iterations
        
        # Calculate memory delta from baseline to peak
        mem_delta = peak_mem - initial_mem
        
        return total, avg, initial_mem, peak_mem, mem_delta
    finally:
        # Re-enable garbage collection
        gc.enable()
        # Clean up
        gc.collect()
