"""
Main entry point for OS Scheduling Algorithm Visualizer.
"""

import sys
from pathlib import Path

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent))

from ui.app import main

if __name__ == "__main__":
    main()
