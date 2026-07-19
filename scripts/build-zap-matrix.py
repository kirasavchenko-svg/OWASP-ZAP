#!/usr/bin/env python3
"""Build a GitHub Actions matrix from enabled entries in targets.yaml."""

import json
import os
import sys

import yaml


def main() -> int:
    with open("targets.yaml", "r", encoding="utf-8") as handle:
        config = yaml.safe_load(handle) or {}

    include = []
    for target in config.get("targets", []):
        if not target.get("enabled", True):
            continue
        name = target.get("name")
        url = target.get("url")
        if not name or not url:
            continue
        include.append(
            {
                "name": name,
                "url": url,
                "owner": target.get("owner", ""),
                "severity_gate": target.get("severity_gate", "high"),
            }
        )

    if not include:
        print("No enabled targets in targets.yaml", file=sys.stderr)
        return 1

    payload = json.dumps({"include": include})
    output_path = os.environ.get("GITHUB_OUTPUT")
    if output_path:
        with open(output_path, "a", encoding="utf-8") as out:
            out.write(f"matrix={payload}\n")
    else:
        print(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
