import os
import sys
import subprocess

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(BASE, "src")

for script in ["download_data.py", "feature_engineering.py"]:
    print("\n" + "=" * 60)
    print("Running:", script)
    print("=" * 60)
    result = subprocess.run([sys.executable, os.path.join(SRC, script)])
    if result.returncode != 0:
        raise SystemExit(result.returncode)

