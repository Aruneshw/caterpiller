#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
python3 -m compileall -q sandnav sandnav.py
python3 -m unittest discover -s tests -v
echo "Python simulation checked. ROS workspace not implemented."
