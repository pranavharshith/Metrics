# latex_plot_generator.py - Generate LaTeX-compatible plots for academic papers
import matplotlib.pyplot as plt
import matplotlib as mpl
import pandas as pd
import numpy as np
import seaborn as sns
from pathlib import Path
import os

class LatexPlotGenerator:
    """Generate publication-quality plots compatible with LaTeX documents"""

    def __init__(self, output_dir="figures/latex_ready"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # LaTeX-compatible styling
        self.latex_style = {
            'font.family': 'serif',
            'font.serif': ['Computer Modern Roman'],
            'font.size': 10,
            'axes.labelsize': 10,
            'axes.titlesize': 10,
            'xtick.labelsize': 9,
            'ytick.labelsize': 9,
            'legend.fontsize': 9,
            'figure.dpi': 300,
            'savefig.dpi': 300,
            'figure.figsize': (6.5, 4),  # Golden ratio for academic papers
        }

        # Apply LaTeX styling
        mpl.rcParams.update(self.latex_style)

        # Set up color palette for consistency
        self.colors = plt.cm.Set2(np.linspace(0, 1, 8))

    def generate_latency_comparison_plot(self, data_file="data/summary.csv"):
        """Generate LaTeX-compatible latency comparison plot"""
        print("[+] Generating LaTeX-compatible latency comparison plot...")

        # Read data
        df = pd.read_csv(data_file)

        # Calculate relative overhead using monolith as baseline
        monolith_latency = df[df['name'] == 'monolith']['median_avg_us'].iloc[0] if len(df[df['name'] == 'monolith']) > 0 else 0

        # Filter out monolith for the comparison plots
        df_plot = df[df['name'] != 'monolith']

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))

        # Left plot: Absolute latency
        bars1 = ax1.bar(df_plot['name'], df_plot['median_avg_us'],
                       color=self.colors[:len(df_plot)], alpha=0.8)

        ax1.set_xlabel('Boundary Type')
        ax1.set_ylabel('Median Latency (µs)')
        ax1.set_title('Absolute Latency Comparison')
        ax1.grid(True, alpha=0.3, axis='y')

        # Add value labels
        for bar, value in zip(bars1, df_plot['median_avg_us']):
            ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.01,
                    '.3f', ha='center', va='bottom', fontsize=9)

        # Right plot: Relative overhead
        relative_overhead = []
        for _, row in df_plot.iterrows():
            if monolith_latency > 0:
                overhead = ((row['median_avg_us'] - monolith_latency) / monolith_latency) * 100
            else:
                overhead = 0
            relative_overhead.append(overhead)

        bars2 = ax2.bar(df_plot['name'], relative_overhead,
                       color=self.colors[:len(df_plot)], alpha=0.8)

        ax2.set_xlabel('Boundary Type')
        ax2.set_ylabel('Relative Overhead (%)')
        ax2.set_title('Performance Overhead vs Monolith Baseline')
        ax2.grid(True, alpha=0.3, axis='y')
        ax2.axhline(y=0, color='black', linestyle='-', alpha=0.3)

        # Add value labels
        for bar, value in zip(bars2, relative_overhead):
            ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1,
                    '+.1f', ha='center', va='bottom', fontsize=9)

        plt.tight_layout()

        # Save as PDF (LaTeX compatible) and PNG
        output_base = self.output_dir / "latency_comparison"
        plt.savefig(f"{output_base}.pdf", bbox_inches='tight', format='pdf')
        plt.savefig(f"{output_base}.png", bbox_inches='tight', format='png', dpi=300)

        plt.close()

        # Generate LaTeX code snippet
        latex_code = self._generate_latex_figure_code(
            "latency_comparison",
            "Comparison of latency and relative overhead across modularity boundary types",
            "fig:latency_comparison"
        )

        with open(f"{output_base}.tex", 'w') as f:
            f.write(latex_code)

        print(f"[✓] LaTeX-compatible latency comparison saved to {output_base}.*")

    def generate_overhead_attribution_plot(self, data_file="data/overhead_attribution.csv"):
        """Generate overhead attribution breakdown plot"""
        print("[+] Generating LaTeX-compatible overhead attribution plot...")

        try:
            with open(data_file, 'r') as f:
                import json
                data = json.load(f)
        except FileNotFoundError:
            print(f"[-] Attribution data not found at {data_file}, skipping...")
            return

        # Extract attribution data
        boundaries = []
        components = []
        contributions = []

        for boundary, boundary_data in data['attribution_breakdown'].items():
            boundaries.append(boundary)
            for component, contribution in boundary_data['component_contributions'].items():
                components.append(component)
                contributions.append(contribution)

        # Create stacked bar chart
        fig, ax = plt.subplots(figsize=(8, 6))

        # Group contributions by boundary
        boundary_groups = {}
        for i, boundary in enumerate(boundaries):
            if boundary not in boundary_groups:
                boundary_groups[boundary] = []
            boundary_groups[boundary].append(contributions[i])

        # Create stacked bars
        bottom = np.zeros(len(set(boundaries)))
        for i, (boundary, contribs) in enumerate(boundary_groups.items()):
            ax.bar([i], contribs, bottom=bottom[i], label=boundary, alpha=0.8)

        ax.set_xlabel('Boundary Type')
        ax.set_ylabel('Latency Contribution (µs)')
        ax.set_title('Overhead Attribution Breakdown')
        ax.legend()
        ax.grid(True, alpha=0.3, axis='y')

        plt.tight_layout()

        # Save files
        output_base = self.output_dir / "overhead_attribution"
        plt.savefig(f"{output_base}.pdf", bbox_inches='tight', format='pdf')
        plt.savefig(f"{output_base}.png", bbox_inches='tight', format='png', dpi=300)

        plt.close()

        # Generate LaTeX code
        latex_code = self._generate_latex_figure_code(
            "overhead_attribution",
            "Detailed breakdown of latency contributions by overhead component",
            "fig:overhead_attribution"
        )

        with open(f"{output_base}.tex", 'w') as f:
            f.write(latex_code)

        print(f"[✓] LaTeX-compatible overhead attribution saved to {output_base}.*")

    def generate_concurrency_scaling_plot(self, data_file="data/results_concurrency.csv"):
        """Generate LaTeX-compatible concurrency scaling plot"""
        print("[+] Generating LaTeX-compatible concurrency scaling plot...")

        df = pd.read_csv(data_file)

        # Group by boundary type and concurrency level
        grouped = df.groupby(['name', 'concurrency'])['latency_median_us'].mean().unstack()

        fig, ax = plt.subplots(figsize=(8, 5))

        # Plot lines for each boundary type
        for i, boundary in enumerate(grouped.index):
            ax.plot(grouped.columns, grouped.loc[boundary],
                   marker='o', linewidth=2, markersize=6,
                   label=boundary, color=self.colors[i])

        ax.set_xlabel('Concurrency Level (Threads)')
        ax.set_ylabel('Median Latency (µs)')
        ax.set_title('Latency Scaling Across Concurrency Levels')
        ax.legend()
        ax.grid(True, alpha=0.3)
        ax.set_xscale('log')

        plt.tight_layout()

        # Save files
        output_base = self.output_dir / "concurrency_scaling"
        plt.savefig(f"{output_base}.pdf", bbox_inches='tight', format='pdf')
        plt.savefig(f"{output_base}.png", bbox_inches='tight', format='png', dpi=300)

        plt.close()

        # Generate LaTeX code
        latex_code = self._generate_latex_figure_code(
            "concurrency_scaling",
            "Performance scaling characteristics across different concurrency levels",
            "fig:concurrency_scaling"
        )

        with open(f"{output_base}.tex", 'w') as f:
            f.write(latex_code)

        print(f"[✓] LaTeX-compatible concurrency scaling saved to {output_base}.*")

    def _generate_latex_figure_code(self, figure_name, caption, label):
        """Generate LaTeX code snippet for including the figure"""
        latex_code = f"""\\begin{{figure}}[H]
\\centering
\\includegraphics[width=\\textwidth]{{{figure_name}.pdf}}
\\caption{{{caption}}}
\\label{{{label}}}
\\end{{figure}}"""
        return latex_code

    def generate_all_latex_plots(self):
        """Generate all LaTeX-compatible plots"""
        print("[+] Generating complete LaTeX-compatible plot suite...")

        self.generate_latency_comparison_plot()
        self.generate_concurrency_scaling_plot()

        # Try to generate overhead attribution if data exists
        self.generate_overhead_attribution_plot()

        print("[✓] All LaTeX-compatible plots generated successfully!")
        print(f"[+] Plots saved to: {self.output_dir}")
        print(f"[+] LaTeX code snippets generated for easy paper integration")

def main():
    """Main entry point for LaTeX plot generation"""
    generator = LatexPlotGenerator()
    generator.generate_all_latex_plots()

if __name__ == "__main__":
    main()
