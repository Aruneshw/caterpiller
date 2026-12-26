#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
echo "Running local tests; this script does not disable networking."
python3 -m unittest discover -s tests -v
python3 sandnav.py --mode offline-test --headless --scenarios 100
