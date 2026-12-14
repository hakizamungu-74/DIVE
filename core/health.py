"""
DIVE - System Health Checker
Version 0.1.0
"""

import sys
from pathlib import Path


# Locate the main DIVE project directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent


def check_system():
    """Check the basic DIVE project environment."""

    print("\n========== DIVE HEALTH CHECK ==========")

    # Check Python version
    print(f"\nPython version: {sys.version.split()[0]}")

    # Check essential project files
    required_items = [
        "main.py",
        "core",
        "carbon",
        "satellite",
        "voice",
        "intelligence",
        "tests"
    ]

    print("\nProject structure:")

    for item in required_items:
        item_path = PROJECT_ROOT / item

        if item_path.exists():
            print(f"[OK] {item}")
        else:
            print(f"[MISSING] {item}")

    print("\n========== CHECK COMPLETE ==========")


if __name__ == "__main__":
    check_system()