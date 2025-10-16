import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from pathlib import Path

def generate_memory_profile():
    """Generate memory profile plot showing memory usage across boundary types"""
    print("[+] Generating memory profile plot...")

    # Create the data from the benchmark results
    data = {
        'name': [],
        'run_id': [],
        'mem_delta_mb': []
    }

    # Add the benchmark results
    results = [
        ('monolith', [8.051, 8.660, 7.848, 7.793, 8.793]),
        ('import_call', [1.133, 1.027, 0.965, 0.000, 0.523]),
        ('dynamic_import', [0.000, 0.000, 1.066, 0.000, 0.000]),
        ('ipc_process', [0.016, 0.000, 0.000, 0.000, 0.000])
    ]

    for name, values in results:
        for run_id, value in enumerate(values, 1):
            data['name'].append(name)
            data['run_id'].append(run_id)
            data['mem_delta_mb'].append(value)

    # Convert to DataFrame
    df = pd.DataFrame(data)

    # Create figure with larger size
    plt.figure(figsize=(12, 8))

    # Create violin plot to show distribution
    violin_parts = plt.violinplot([group['mem_delta_mb'] for name, group in df.groupby('name')],
                                positions=range(len(results)),
                                showmeans=True)

    # Add individual points for better visibility
    for i, (name, _) in enumerate(results):
        group = df[df['name'] == name]
        plt.scatter([i] * len(group), group['mem_delta_mb'], 
                   alpha=0.6, color='red', label='Individual measurements' if i == 0 else "")

    # Customize plot
    plt.title('Memory Usage Delta Across Boundary Types', fontsize=14, pad=20)
    plt.xlabel('Boundary Type', fontsize=12)
    plt.ylabel('Memory Delta (MB)', fontsize=12)
    plt.grid(True, alpha=0.3)

    # Add mean values as text
    for i, (name, values) in enumerate(results):
        mean_val = np.mean(values)
        plt.text(i, plt.ylim()[1] * 0.95, f'Mean: {mean_val:.3f} MB',
                horizontalalignment='center', fontsize=10)

    # Set x-axis labels
    plt.xticks(range(len(results)), [name for name, _ in results], rotation=45)

    # Add legend
    plt.legend()

    # Print statistics
    print("\nMemory Statistics (MB):")
    print("-" * 50)
    for name, values in results:
        print(f"\n{name}:")
        print(f"  Mean:   {np.mean(values):.3f}")
        print(f"  Std:    {np.std(values):.3f}")
        print(f"  Min:    {np.min(values):.3f}")
        print(f"  Max:    {np.max(values):.3f}")

    # Create output directory if it doesn't exist
    output_dir = Path("figures/extended")
    output_dir.mkdir(parents=True, exist_ok=True)

    # Adjust layout to prevent label cutoff
    plt.tight_layout()

    # Save with high DPI
    plt.savefig(output_dir / "memory_profile.png", 
               dpi=300, 
               bbox_inches='tight',
               pad_inches=0.5)
    print("\n[✓] Plot saved to figures/extended/memory_profile.png")

    # Close the figure
    plt.close()

if __name__ == "__main__":
    generate_memory_profile()