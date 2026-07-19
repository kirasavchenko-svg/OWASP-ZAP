#!/usr/bin/env python3
"""Create a Jira ticket from a ZAP JSON report (optional integration)."""

import argparse
import json
import os
import sys
from typing import Any

import requests


def load_json(path: str) -> Any:
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def build_summary(report: dict[str, Any], target: str, owner: str) -> tuple[str, str]:
    site = "unknown-site"
    high = medium = low = info = 0

    for item in report.get("site", []):
        site = item.get("@name", site)
        for alert in item.get("alerts", []):
            risk = str(alert.get("riskcode", "")).strip()
            if risk == "3":
                high += 1
            elif risk == "2":
                medium += 1
            elif risk == "1":
                low += 1
            elif risk == "0":
                info += 1

    title = f"[DAST] ZAP findings for {target} ({site})"
    owner_line = f"Owner: {owner}\n" if owner else ""
    body = (
        "Automated OWASP ZAP baseline scan detected findings.\n\n"
        f"Target: {target}\n"
        f"{owner_line}"
        f"Site: {site}\n"
        f"High: {high}\n"
        f"Medium: {medium}\n"
        f"Low: {low}\n"
        f"Informational: {info}\n\n"
        "Download the workflow artifact for full HTML/JSON reports."
    )
    return title, body


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--report", required=True)
    parser.add_argument("--target", required=True)
    parser.add_argument("--project-key", default=os.getenv("JIRA_PROJECT_KEY", "VULNER"))
    parser.add_argument("--owner", default="")
    parser.add_argument("--skip-if-unconfigured", action="store_true")
    args = parser.parse_args()

    if args.skip_if_unconfigured and not all(
        [os.getenv("JIRA_BASE_URL"), os.getenv("JIRA_EMAIL"), os.getenv("JIRA_API_TOKEN")]
    ):
        print("Jira not configured; skipping.")
        return 0

    if not os.path.exists(args.report):
        print(f"Report not found: {args.report}", file=sys.stderr)
        return 1

    report = load_json(args.report)
    summary, description = build_summary(report, args.target, args.owner)

    response = requests.post(
        f"{os.environ['JIRA_BASE_URL'].rstrip('/')}/rest/api/3/issue",
        auth=(os.environ["JIRA_EMAIL"], os.environ["JIRA_API_TOKEN"]),
        headers={"Accept": "application/json", "Content-Type": "application/json"},
        json={
            "fields": {
                "project": {"key": args.project_key},
                "summary": summary,
                "description": description,
                "issuetype": {"name": os.getenv("JIRA_ISSUE_TYPE", "Task")},
                "labels": ["security", "dast", "zap"],
            }
        },
        timeout=30,
    )
    response.raise_for_status()
    print(f"Created Jira issue: {response.json()['key']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
