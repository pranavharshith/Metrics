#!/usr/bin/env python3
"""
Performance Analysis Framework for Modular Systems
Measures execution time and memory impact across different boundary types.
"""

import argparse
import statistics
import csv
import os
import time
from bench_impls import (
    monolith_work, 
    import_call_work, 
    dynamic_import_work, 
    IPCProc, 
    measure, 
    process_rss_mb
)

def run_benchmark(name, fn, iters):
    """Execute performance measurement for a given boundary implementation"""
    perf_data = measure(fn, iterations=iters)
    total_time, avg_time, initial_mem, peak_mem, mem_impact = perf_data
    
    return {
        "name": name,
        "iterations": iters,
        "total_s": total_time,
        "avg_us": avg_time * 1e6,  # Convert to microseconds
        "rss_mb_before": initial_mem,
        "rss_mb_after": peak_mem,
        "rss_delta_mb": mem_impact
    }

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--iters", type=int, default=20000, help="calls per test")
    parser.add_argument("--repeat", type=int, default=5, help="how many repeated runs per experiment")
    parser.add_argument("--out", type=str, default="results.csv", help="CSV output file")
    args = parser.parse_args()

    experiments = [
        ("monolith", monolith_work, args.iters),
        ("import_call", import_call_work, args.iters),
        ("dynamic_import", dynamic_import_work, min(args.iters, 2000)),
    ]

    # create CSV header if missing
    first_run = not os.path.exists(args.out)
    with open(args.out, "w", newline="") as f:  # Use "w" to start fresh
        writer = csv.DictWriter(f, fieldnames=["timestamp","run_id","name","iterations","total_s","avg_us","rss_mb_before","rss_mb_after","rss_delta_mb"])
        writer.writeheader()

        for run_id in range(1, args.repeat + 1):
            timestamp = time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime())
            # re-instantiate IPC per run to avoid leakage
            ipc = IPCProc()
            for name, fn, iters in experiments:
                rec = run_benchmark(name, fn, iters)
                rec_out = {
                    "timestamp": timestamp,
                    "run_id": run_id,
                    "name": rec["name"],
                    "iterations": rec["iterations"],
                    "total_s": f"{rec['total_s']:.6f}",
                    "avg_us": f"{rec['avg_us']:.6f}",
                    "rss_mb_before": f"{rec['rss_mb_before']:.3f}",
                    "rss_mb_after": f"{rec['rss_mb_after']:.3f}",
                    "rss_delta_mb": f"{rec['rss_delta_mb']:.3f}"
                }
                writer.writerow(rec_out)
                print(f"Recorded: run {run_id} | {rec['name']} | avg {rec['avg_us']:.3f} µs | rss Δ {rec['rss_delta_mb']:.3f} MB")
            # ipc test at end to avoid pipe conflicts
            rec = run_benchmark("ipc_process", ipc.call, args.iters)
            rec_out = {
                "timestamp": timestamp,
                "run_id": run_id,
                "name": rec["name"],
                "iterations": rec["iterations"],
                "total_s": rec['total_s'],
                "avg_us": rec['avg_us'],
                "mem_before_mb": rec['rss_mb_before'],
                "mem_after_mb": rec['rss_mb_after'],
                "mem_delta_mb": rec['rss_delta_mb']
            }
            writer.writerow(rec_out)
            print(f"Recorded: run {run_id} | ipc_process | avg {rec['avg_us']:.3f} µs | rss Δ {rec['rss_delta_mb']:.3f} MB")
            ipc.close()

if __name__ == "__main__":
    main()
