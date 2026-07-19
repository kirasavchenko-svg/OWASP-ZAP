#!/usr/bin/env bash
set -euo pipefail

TARGET_NAME="${1:?target name required}"
TARGET_URL="${2:?target url required}"
REPORT_DIR="reports/${TARGET_NAME}"

mkdir -p "${REPORT_DIR}"

docker run --rm \
  -v "${PWD}:/zap/wrk:rw" \
  ghcr.io/zaproxy/zaproxy:stable \
  zap-baseline.py \
    -t "${TARGET_URL}" \
    -r "${REPORT_DIR}/zap-report.html" \
    -J "${REPORT_DIR}/zap-report.json" \
    -w "${REPORT_DIR}/zap-report.md" \
    -c zap/rules.tsv \
    -I
