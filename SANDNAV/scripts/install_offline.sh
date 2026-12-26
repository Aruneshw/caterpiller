#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
echo "Simulation requires Python 3 only; no packages installed."
bash scripts/check_dependencies.sh
bash scripts/build_workspace.sh
echo "Full Jetson/ROS offline installation is not implemented."
