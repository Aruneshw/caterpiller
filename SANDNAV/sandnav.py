#!/usr/bin/env python3
"""SANDNAV experimental simulator and environment diagnostics."""
import argparse
import json
import platform
import sys
from sandnav.simulation import ascii_map, scenario


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", required=True, choices=("simulation", "camera", "perception",
                        "localization", "navigation", "diagnostics", "offline-test"))
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--scenarios", type=int, default=1)
    parser.add_argument("--headless", action="store_true")
    args = parser.parse_args()
    if args.mode in ("simulation", "offline-test"):
        if args.scenarios < 1:
            parser.error("--scenarios must be at least 1")
        results = [scenario(args.seed + i) for i in range(args.scenarios)]
        if not args.headless and len(results) == 1:
            print(ascii_map(results[0]["map"], results[0]["path"]))
        print(json.dumps({"scenarios": len(results), "seed_start": args.seed,
              "paths_found": sum(r["path_found"] for r in results),
              "centerline_collisions": sum(r["centerline_collisions"] for r in results),
              "limitations": "Full-arena synthetic scan; no robot physics or real sensors."}))
        return 0
    if args.mode == "diagnostics":
        print(json.dumps({"platform": platform.platform(), "architecture": platform.machine(),
                          "python": sys.version.split()[0], "physical_motors": "not implemented; inhibited",
                          "ros": "not integrated", "jetson": "unverified"}))
        return 0
    print(f"{args.mode} mode is not implemented; physical motors remain inhibited.", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
