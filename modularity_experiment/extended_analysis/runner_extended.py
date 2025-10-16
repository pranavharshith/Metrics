# runner_extended.py - Extended benchmark runner with concurrency, memory, and CPU profiling
import argparse, statistics, csv, os, time, json
from bench_impls_extended import (
    monolith_work, import_call_work, dynamic_import_work, IPCProc,
    measure_with_profiling, run_concurrency_test, run_statistical_analysis
)

def run_detailed_benchmark(name, fn, iters, profile_cpu=True):
    """Run benchmark with comprehensive profiling"""
    results = []

    for run_id in range(1, 6):  # 5 statistical runs
        print(f"[+] Running {name} - Statistical run {run_id}/5")

        result = measure_with_profiling(fn, iterations=iters, profile_cpu=profile_cpu)

        results.append({
            'timestamp': time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime()),
            'run_id': run_id,
            'name': name,
            'iterations': result['iterations'],
            'total_time_s': f"{result['total_time']:.6f}",
            'avg_time_us': f"{result['avg_time'] * 1e6:.6f}",
            'mem_before_mb': f"{result['mem_before']:.3f}",
            'mem_after_mb': f"{result['mem_after']:.3f}",
            'mem_delta_mb': f"{result['mem_delta']:.3f}",
            'cpu_time_s': f"{result['cpu_time']:.6f}"
        })

    return results

def run_concurrency_benchmarks(name, fn):
    """Run concurrency tests at different levels"""
    concurrency_levels = [10, 100, 1000]
    results = []

    for level in concurrency_levels:
        print(f"[+] Running {name} concurrency test - {level} threads")

        for run_id in range(1, 6):  # 5 statistical runs
            result = run_concurrency_test(fn, level, calls_per_thread=1000)

            # Calculate statistics for this run
            stats = run_statistical_analysis(result['latencies'])

            results.append({
                'timestamp': time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime()),
                'run_id': run_id,
                'name': name,
                'concurrency': level,
                'total_time_s': f"{result['total_time']:.6f}",
                'total_calls': result['total_calls'],
                'throughput_calls_per_sec': f"{result['throughput']:.2f}",
                'avg_time_us': f"{result['avg_time'] * 1e6:.6f}",
                'mem_before_mb': f"{result['mem_before']:.3f}",
                'mem_after_mb': f"{result['mem_after']:.3f}",
                'mem_delta_mb': f"{result['mem_delta']:.3f}",
                'latency_mean_us': f"{stats['mean'] * 1e6:.6f}",
                'latency_median_us': f"{stats['median'] * 1e6:.6f}",
                'latency_std_dev_us': f"{stats['std_dev'] * 1e6:.6f}",
                'latency_min_us': f"{stats['min'] * 1e6:.6f}",
                'latency_max_us': f"{stats['max'] * 1e6:.6f}"
            })

    return results

def save_results_to_csv(results, filename, fieldnames):
    """Save results to CSV with proper header management"""
    first_run = not os.path.exists(filename)
    with open(filename, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if first_run:
            writer.writeheader()
        for result in results:
            writer.writerow(result)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--iters", type=int, default=20000, help="calls per test")
    parser.add_argument("--concurrency-levels", nargs='+', type=int, default=[10, 100, 1000], help="concurrency levels to test")
    parser.add_argument("--output-dir", type=str, default="../data", help="output directory")
    args = parser.parse_args()

    # Create output directory if it doesn't exist
    os.makedirs(args.output_dir, exist_ok=True)

    print("[+] Starting extended modularity benchmarks...")

    # Define experiments
    experiments = [
        ("monolith", monolith_work, args.iters),
        ("import_call", import_call_work, args.iters),
        ("dynamic_import", dynamic_import_work, min(args.iters, 2000)),  # Reduced for dynamic import
    ]

    # 1. Run detailed profiling benchmarks
    print("[+] Running detailed profiling benchmarks...")
    all_detailed_results = []

    for name, fn, iters in experiments:
        results = run_detailed_benchmark(name, fn, iters)
        all_detailed_results.extend(results)

    # Save detailed results
    detailed_fieldnames = [
        'timestamp', 'run_id', 'name', 'iterations', 'total_time_s', 'avg_time_us',
        'mem_before_mb', 'mem_after_mb', 'mem_delta_mb', 'cpu_time_s'
    ]
    save_results_to_csv(all_detailed_results, f"{args.output_dir}/results_detailed.csv", detailed_fieldnames)
    print(f"[✓] Detailed benchmark results saved to {args.output_dir}/results_detailed.csv")

    # 2. Run concurrency benchmarks
    print("[+] Running concurrency benchmarks...")
    all_concurrency_results = []

    for name, fn, _ in experiments:
        results = run_concurrency_benchmarks(name, fn)
        all_concurrency_results.extend(results)

    # Save concurrency results
    concurrency_fieldnames = [
        'timestamp', 'run_id', 'name', 'concurrency', 'total_time_s', 'total_calls',
        'throughput_calls_per_sec', 'avg_time_us', 'mem_before_mb', 'mem_after_mb',
        'mem_delta_mb', 'latency_mean_us', 'latency_median_us', 'latency_std_dev_us',
        'latency_min_us', 'latency_max_us'
    ]
    save_results_to_csv(all_concurrency_results, f"{args.output_dir}/results_concurrency.csv", concurrency_fieldnames)
    print(f"[✓] Concurrency benchmark results saved to {args.output_dir}/results_concurrency.csv")

    # 3. Generate variance report
    print("[+] Generating variance analysis...")
    generate_variance_report(all_detailed_results, all_concurrency_results, args.output_dir)

    print("[+] Extended benchmark suite completed successfully!")

def generate_variance_report(detailed_results, concurrency_results, output_dir):
    """Generate comprehensive variance analysis"""
    variance_data = []

    # Analyze detailed results by boundary type
    for boundary_type in ['monolith', 'import_call', 'dynamic_import', 'ipc_process']:
        # Filter results for this boundary type
        boundary_detailed = [r for r in detailed_results if r['name'] == boundary_type]
        boundary_concurrency = [r for r in concurrency_results if r['name'] == boundary_type]

        if boundary_detailed:
            # Extract latencies for variance analysis
            latencies = [float(r['avg_time_us']) for r in boundary_detailed]
            stats = run_statistical_analysis(latencies)

            variance_data.append({
                'boundary_type': boundary_type,
                'test_type': 'detailed',
                'mean_us': f"{stats['mean']:.6f}",
                'median_us': f"{stats['median']:.6f}",
                'std_dev_us': f"{stats['std_dev']:.6f}",
                'variance_us2': f"{stats['variance']:.6f}",
                'min_us': f"{stats['min']:.6f}",
                'max_us': f"{stats['max']:.6f}",
                'sample_size': stats['count'],
                'coefficient_of_variation': f"{(stats['std_dev']/stats['mean'])*100:.2f}" if stats['mean'] > 0 else "N/A"
            })

        if boundary_concurrency:
            # Analyze concurrency results (use median latency for consistency)
            latencies = [float(r['latency_median_us']) for r in boundary_concurrency]
            stats = run_statistical_analysis(latencies)

            variance_data.append({
                'boundary_type': boundary_type,
                'test_type': 'concurrency',
                'mean_us': f"{stats['mean']:.6f}",
                'median_us': f"{stats['median']:.6f}",
                'std_dev_us': f"{stats['std_dev']:.6f}",
                'variance_us2': f"{stats['variance']:.6f}",
                'min_us': f"{stats['min']:.6f}",
                'max_us': f"{stats['max']:.6f}",
                'sample_size': stats['count'],
                'coefficient_of_variation': f"{(stats['std_dev']/stats['mean'])*100:.2f}" if stats['mean'] > 0 else "N/A"
            })

    # Save variance report
    variance_fieldnames = [
        'boundary_type', 'test_type', 'mean_us', 'median_us', 'std_dev_us',
        'variance_us2', 'min_us', 'max_us', 'sample_size', 'coefficient_of_variation'
    ]
    save_results_to_csv(variance_data, f"{output_dir}/variance_report.csv", variance_fieldnames)
    print(f"[✓] Variance analysis written to {output_dir}/variance_report.csv")

if __name__ == "__main__":
    main()
