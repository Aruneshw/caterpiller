#!/usr/bin/env bash
set -eu
echo "Architecture: $(uname -m)"
echo "OS: $(. /etc/os-release; echo "$PRETTY_NAME")"
python3 --version
if [ -f /etc/nv_tegra_release ]; then cat /etc/nv_tegra_release; else echo "JetPack: not detected"; fi
if command -v ros2 >/dev/null 2>&1; then ros2 --help >/dev/null; echo "ROS 2: available"; else echo "ROS 2: not available"; fi
