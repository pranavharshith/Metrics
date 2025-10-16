# Implementation Reproduction Protocol

Zero-Overhead Modularity Research - Technical Implementation Guide

## System Requirements

Hardware Configuration
- Processor: x86_64 architecture
- Memory: Minimum 8GB RAM
- Storage: 1GB available space

Software Requirements
- Operating System: Windows 10/11, Linux kernel 5.x, or macOS 12+
- Python Runtime: Version 3.12 or later
- Version Control: Git 2.35+
- Development Tools: C++ compiler (for cross-language tests)

### Installation Steps
1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd METRICS
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Running Experiments

### Memory Profiling
The memory profiling system requires specific configuration for accurate results:

1. **Environment Preparation**
   ```python
   # Ensure clean memory state
   import gc
   gc.collect()
   ```

2. **Measurement Process**
   - Disable garbage collection during measurements
   - Take multiple memory samples per run
   - Monitor peak memory usage rather than end-state
   - Re-enable garbage collection after measurements

3. **Data Collection**
   ```bash
   python modularity_experiment/runner.py --iters 20000 --repeat 5
   ```

### Visualization Generation
Generate all plots and analysis:
```bash
python latex_plot_generator.py
```

## Results Validation

1. **Memory Delta Verification**
   - Monolithic: Expect 7-9 MB delta
   - Import boundaries: 0.5-1.1 MB impact
   - Dynamic loading: Variable 0-1.1 MB
   - Process boundaries: 0-0.016 MB

2. **Data Location**
   - Raw data: `/data/results_detailed.csv`
   - Plots: `/figures/extended/`
   - Analysis: `/paper_artifacts/`

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run Core Experiments
```bash
# Basic modularity benchmarks
python modularity_experiment/runner.py --iters 20000 --repeat 5

# Generate basic visualizations
python modularity_experiment/aggregate_and_plot.py
```

### 4. Run Extended Analysis (Optional)
```bash
# Extended benchmarks with concurrency and profiling
python modularity_experiment/extended_analysis/runner_extended.py --iters 20000

# Generate advanced visualizations
python modularity_experiment/extended_analysis/plotter.py
```

### 5. View Results
- **Core Results**: `data/` directory contains CSV files with benchmark results
- **Core Figures**: `figures/core/` contains basic visualizations
- **Extended Results**: `data/` contains advanced profiling data
- **Extended Figures**: `figures/extended/` contains comprehensive visualizations

## Environment Setup

### Hardware Requirements
- **CPU**: Multi-core processor (2+ cores recommended for concurrency testing)
- **RAM**: 4GB minimum, 8GB recommended for large-scale experiments
- **Storage**: 1GB free space for results and figures

### Software Requirements
- **Python**: 3.8 or higher
- **Operating System**: Windows 10/11 with WSL, Linux, or macOS
- **Dependencies**: All listed in `requirements.txt`

## Detailed Execution

### Core Benchmark Suite
```bash
# Run with custom parameters
python modularity_experiment/runner.py \
    --iters 50000 \
    --repeat 10 \
    --out custom_results.csv
```

### Extended Analysis Suite
```bash
# Full extended analysis
python modularity_experiment/extended_analysis/runner_extended.py \
    --iters 20000 \
    --concurrency-levels 10 100 1000
```

## Data Structure

### Output Directories
- **`data/`**: All CSV results and statistical data
- **`figures/core/`**: Basic visualizations (latency distributions, comparisons)
- **`figures/extended/`**: Advanced visualizations (scaling analysis, profiling)
- **`modularity_experiment/`**: Source code and core implementation
- **`paper_artifacts/`**: Academic documentation and paper materials

### Key Files
- **`results.csv`**: Raw benchmark data from core experiments
- **`results_detailed.csv`**: Extended profiling data with memory/CPU metrics
- **`results_concurrency.csv`**: Concurrency scaling analysis results
- **`variance_report.csv`**: Statistical analysis and reliability metrics

## Troubleshooting

### Common Issues

1. **Import Errors**
   ```bash
   # Ensure you're in the project root
   cd METRICS
   pip install -r requirements.txt
   ```

2. **Memory Issues**
   ```bash
   # Reduce iteration count for large experiments
   python modularity_experiment/runner.py --iters 10000
   ```

3. **Plotting Issues**
   ```bash
   # Install matplotlib backend
   pip install PyQt5  # or tkinter
   ```

### Validation Checks
```bash
# Check if all required files exist
ls -la data/
ls -la figures/core/
ls -la figures/extended/

# Verify Python imports work
python -c "import pandas, matplotlib, psutil; print('All dependencies OK')"
```

## Academic Citation

When using this research framework, please cite:
```
Zero-Overhead Modularity Research Framework.
Generated reproducible research environment.
```

## Support

For issues or questions about reproducibility:
1. Verify environment matches hardware/software specifications
2. Consult the academic documentation in `paper_artifacts/`

---
