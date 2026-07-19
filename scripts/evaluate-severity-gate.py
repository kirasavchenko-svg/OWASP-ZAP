#!/usr/bin/env python3
"""Fail CI when ZAP findings exceed a target severity gate."""

import argparse
import json
import sys
from typing import Any

RISK_LEVELS = {"high": 3, "medium": 2, "low": 1, "info": 0}


def load_json(path: str) -> Any:
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def count_by_risk(report: dict[str, Any]) -> dict[str, int]:
    counts = {"high": 0, "medium": 0, "low": 0, "info": 0}
    for site in report.get("site", []):
        for alert in site.get("alerts", []):
            risk = str(alert.get("riskcode", "")).strip()
            if risk == "3":
                counts["high"] += 1
            elif risk == "2":
                counts["medium"] += 1
            elif risk == "1":
                counts["low"] += 1
            elif risk == "0":
                counts["info"] += 1
    return counts


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--report", required=True)
    parser.add_argument("--gate", default="high", choices=sorted(RISK_LEVELS.keys()))
    args = parser.parse_args()

    report = load_json(args.report)
    counts = count_by_risk(report)
    threshold = RISK_LEVELS[args.gate]

    print(
        f"Findings: high={counts['high']}, medium={counts['medium']}, "
        f"low={counts['low']}, info={counts['info']}"
    )
    print(f"Severity gate: {args.gate}")

    failures = {
        level: count
        for level, count in counts.items()
        if RISK_LEVELS[level] >= threshold and count > 0
    }
    if failures:
        print(f"Gate failed at or above {args.gate}: {failures}", file=sys.stderr)
        return 1

    print("Severity gate passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
