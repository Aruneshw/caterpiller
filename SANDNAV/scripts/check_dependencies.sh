#!/usr/bin/env bash
set -eu
python3 -c 'import sys; print("Simulation dependencies: Python standard library only; Python",sys.version.split()[0])'
