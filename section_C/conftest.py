"""Lets both test files import the PR (pr/fix.py) and the reviewer's fix (reference/reference_fix.py)."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE / "pr"), str(HERE / "reference")]
