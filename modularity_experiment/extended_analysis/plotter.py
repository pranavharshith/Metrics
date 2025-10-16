# extended_analysis_plotter.py - Generate all required visualizations for extended analysis
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
from pathlib import Path

# Set style for consistent, publication-quality plots
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")

def create_latency_scaling_plot():
    """Create latency scaling visualization"""
    # Read concurrency results
    df = pd.read_csv('../../data/results_concurrency.csv')

    # Group by boundary type and concurrency level
    grouped = df.groupby(['name', 'concurrency'])['latency_median_us'].mean().unstack()

    fig, ax = plt.subplots(figsize=(10, 6))

    # Plot lines for each boundary type
    for boundary in grouped.index:
        ax.plot(grouped.columns, grouped.loc[boundary],
               marker='o', linewidth=2, markersize=8, label=boundary)

    ax.set_xlabel('Concurrency Level (Threads)', fontsize=12)
    ax.set_ylabel('Median Latency (µs)', fontsize=12)
    ax.set_title('Latency Scaling Across Concurrency Levels', fontsize=14, fontweight='bold')
    ax.legend(title='Boundary Type', bbox_to_anchor=(1.05, 1), loc='upper left')
    ax.grid(True, alpha=0.3)
    ax.set_xscale('log')

    plt.tight_layout()
    plt.savefig('../../figures/extended/latency_scaling.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("[✓] Latency scaling plot created")

def create_memory_profile_plot():
    """Create memory usage profile visualization"""
    # Read detailed results
    df = pd.read_csv('../../data/results_detailed.csv')

    # Group by boundary type
    grouped = df.groupby('name')['mem_delta_mb'].mean()

    fig, ax = plt.subplots(figsize=(8, 6))

    colors = plt.cm.Set3(np.linspace(0, 1, len(grouped)))
    bars = ax.bar(grouped.index, grouped.values, color=colors, alpha=0.8)

    ax.set_xlabel('Boundary Type', fontsize=12)
    ax.set_ylabel('Memory Delta (MB)', fontsize=12)
    ax.set_title('Memory Usage by Boundary Type', fontsize=14, fontweight='bold')

    # Add value labels on bars
    for bar, value in zip(bars, grouped.values):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.001,
               f'{value:.8f}', ha='center', va='bottom', fontsize=10)

    ax.grid(True, alpha=0.3, axis='y')
    plt.tight_layout()
    plt.savefig('../../figures/extended/memory_profile.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("[✓] Memory profile plot created")

def create_cpu_usage_plot():
    """Create CPU usage visualization"""
    # Read detailed results
    df = pd.read_csv('../../data/results_detailed.csv')

    # Group by boundary type
    grouped = df.groupby('name')['cpu_time_s'].mean()

    fig, ax = plt.subplots(figsize=(8, 6))

    colors = plt.cm.Set2(np.linspace(0, 1, len(grouped)))
    bars = ax.bar(grouped.index, grouped.values, color=colors, alpha=0.8)

    ax.set_xlabel('Boundary Type', fontsize=12)
    ax.set_ylabel('CPU Time (seconds)', fontsize=12)
    ax.set_title('CPU Usage by Boundary Type', fontsize=14, fontweight='bold')

    # Add value labels on bars
    for bar, value in zip(bars, grouped.values):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height(),
               f'{value:.4f}', ha='center', va='bottom', fontsize=10)

    ax.grid(True, alpha=0.3, axis='y')
    plt.tight_layout()
    plt.savefig('../../figures/extended/cpu_usage.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("[✓] CPU usage plot created")

def create_stddev_boxplot():
    """Create standard deviation boxplot"""
    # Read variance report
    df = pd.read_csv('../../data/variance_report.csv')

    # Filter for detailed test results only
    df_detailed = df[df['test_type'] == 'detailed']

    fig, ax = plt.subplots(figsize=(10, 6))

    # Create boxplot
    bp = ax.boxplot([df_detailed[df_detailed['boundary_type'] == boundary]['std_dev_us'].values
                    for boundary in df_detailed['boundary_type'].unique()],
                   labels=df_detailed['boundary_type'].unique(),
                   patch_artist=True)

    # Customize box colors
    colors = plt.cm.Set3(np.linspace(0, 1, len(df_detailed['boundary_type'].unique())))
    for patch, color in zip(bp['boxes'], colors):
        patch.set_facecolor(color)
        patch.set_alpha(0.7)

    ax.set_xlabel('Boundary Type', fontsize=12)
    ax.set_ylabel('Standard Deviation (µs)', fontsize=12)
    ax.set_title('Latency Variability by Boundary Type', fontsize=14, fontweight='bold')
    ax.grid(True, alpha=0.3, axis='y')

    plt.tight_layout()
    plt.savefig('../../figures/extended/stddev_boxplot.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("[✓] Standard deviation boxplot created")

def create_overhead_comparison_plot():
    """Create comprehensive overhead comparison visualization"""
    # Read summary data from original experiments
    df_original = pd.read_csv('../../data/summary.csv')

    # Read extended data
    df_detailed = pd.read_csv('../../data/results_detailed.csv')
    df_concurrency = pd.read_csv('../../data/results_concurrency.csv')

    # Calculate baseline (monolith) performance
    monolith_baseline = df_original[df_original['name'] == 'monolith']['median_avg_us'].iloc[0]

    # Calculate overhead percentages for each boundary type
    overhead_data = []
    for _, row in df_original.iterrows():
        if row['name'] != 'monolith':
            overhead_pct = ((row['median_avg_us'] - monolith_baseline) / monolith_baseline) * 100
            overhead_data.append({
                'boundary': row['name'],
                'latency_us': row['median_avg_us'],
                'overhead_pct': overhead_pct
            })

    df_overhead = pd.DataFrame(overhead_data)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))

    # Left plot: Absolute latency
    colors = plt.cm.Set3(np.linspace(0, 1, len(df_overhead)))
    bars1 = ax1.bar(df_overhead['boundary'], df_overhead['latency_us'],
                   color=colors, alpha=0.8)

    ax1.set_xlabel('Boundary Type', fontsize=12)
    ax1.set_ylabel('Median Latency (µs)', fontsize=12)
    ax1.set_title('Absolute Latency by Boundary Type', fontsize=14, fontweight='bold')
    ax1.grid(True, alpha=0.3, axis='y')

    # Add value labels
    for bar, value in zip(bars1, df_overhead['latency_us']):
        ax1.text(bar.get_x() + bar.get_width() / 2, bar.get_height(),
                f'{value:.3f}', ha='center', va='bottom', fontsize=10)

    # Right plot: Overhead percentage
    bars2 = ax2.bar(df_overhead['boundary'], df_overhead['overhead_pct'],
                   color=colors, alpha=0.8)

    ax2.set_xlabel('Boundary Type', fontsize=12)
    ax2.set_ylabel('Overhead (%)', fontsize=12)
    ax2.set_title('Relative Overhead vs Monolith Baseline', fontsize=14, fontweight='bold')
    ax2.grid(True, alpha=0.3, axis='y')
    ax2.axhline(y=0, color='black', linestyle='-', alpha=0.3)

    # Add value labels
    for bar, value in zip(bars2, df_overhead['overhead_pct']):
        ax2.text(bar.get_x() + bar.get_width() / 2, bar.get_height(),
                f'{value:+.1f}%', ha='center', va='bottom', fontsize=10)

    plt.tight_layout()
    plt.savefig('../../figures/extended/overhead_comparison.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("[✓] Overhead comparison plot created")

def create_throughput_analysis_plot():
    """Create throughput analysis visualization"""
    # Read concurrency results
    df = pd.read_csv('../../data/results_concurrency.csv')

    # Group by boundary type and concurrency level
    grouped = df.groupby(['name', 'concurrency'])['throughput_calls_per_sec'].mean().unstack()

    fig, ax = plt.subplots(figsize=(10, 6))

    # Plot lines for each boundary type
    for boundary in grouped.index:
        ax.plot(grouped.columns, grouped.loc[boundary],
               marker='s', linewidth=2, markersize=8, label=boundary)

    ax.set_xlabel('Concurrency Level (Threads)', fontsize=12)
    ax.set_ylabel('Throughput (Calls/Second)', fontsize=12)
    ax.set_title('Throughput Scaling Across Concurrency Levels', fontsize=14, fontweight='bold')
    ax.legend(title='Boundary Type', bbox_to_anchor=(1.05, 1), loc='upper left')
    ax.grid(True, alpha=0.3)
    ax.set_xscale('log')
    ax.set_yscale('log')

    plt.tight_layout()
    plt.savefig('../../figures/extended/throughput_analysis.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("[✓] Throughput analysis plot created")

def main():
    """Generate all required visualizations"""
    print("[+] Creating extended analysis visualizations...")

    # Create figures directory if it doesn't exist
    Path('../../figures/extended').mkdir(exist_ok=True)

    # Generate all plots
    create_latency_scaling_plot()
    create_memory_profile_plot()
    create_cpu_usage_plot()
    create_stddev_boxplot()
    create_overhead_comparison_plot()
    create_throughput_analysis_plot()

    print("[✓] All visualizations completed successfully!")

if __name__ == "__main__":
    main()
