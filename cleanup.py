# Script to clean up duplicate files and standardize data location
import shutil
import os
from pathlib import Path

# Define the standard data directory
DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)

# List of files to keep in the data directory
standard_files = {
    "results.csv": DATA_DIR / "results.csv",
    "results_detailed.csv": DATA_DIR / "results_detailed.csv",
    "results_concurrency.csv": DATA_DIR / "results_concurrency.csv",
    "variance_report.csv": DATA_DIR / "variance_report.csv",
    "summary.csv": DATA_DIR / "summary.csv"
}

# Remove duplicate files and keep only the ones in data/
def cleanup_duplicates():
    """Clean up duplicate CSV files and standardize location"""
    for root, _, files in os.walk("."):
        for file in files:
            if file in standard_files:
                source = Path(root) / file
                target = standard_files[file]
                
                # Skip if it's already in the right place
                if source == target:
                    continue
                    
                print(f"Moving {source} -> {target}")
                if target.exists():
                    print(f"Removing duplicate: {source}")
                    source.unlink()
                else:
                    shutil.move(source, target)

if __name__ == "__main__":
    cleanup_duplicates()