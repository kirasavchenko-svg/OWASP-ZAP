# OWASP-ZAP

Centralized OWASP ZAP DAST scanning for staging and pre-production applications.

Security owns this repo. Developers only provide staging URLs, credentials (if needed), and team ownership.

## Architecture

```text
OWASP-ZAP repo
        ↓
scheduled / manual GitHub Action
        ↓
reads targets.yaml
        ↓
runs OWASP ZAP Docker scan per app
        ↓
uploads HTML / JSON / Markdown artifacts
        ↓
creates GitHub issue (and optional Jira ticket)
        ↓
optional: store reports in S3 for audit evidence
        ↓
Wiz remains correlation layer for cloud/container/code risks
```

OWASP ZAP does **not** have a native Wiz integration. ZAP findings go to **GitHub Issues / Jira / SIEM / S3** — not directly into Wiz unless you build custom ingestion.

| Area | Tool |
| --- | --- |
| Cloud / container / IaC / SBOM / code risk | Wiz |
| Runtime web/API DAST | OWASP ZAP |
| Evidence storage (MVP) | GitHub artifacts |
| Evidence storage (Phase 2) | S3 |
| Ticketing | GitHub Issues + optional Jira |
| Correlation | Wiz + Jira labels / service ownership |

## Repository layout

```text
.github/workflows/zap-scan.yml   # Central DAST workflow
targets.yaml                     # Staging target inventory
zap/rules.tsv                    # ZAP alert policy (WARN by default)
scripts/
  run-zap.sh                     # Docker baseline scan wrapper
  build-zap-matrix.py            # Matrix builder from targets.yaml
  create-jira-ticket.py          # Optional Jira integration
  evaluate-severity-gate.py      # Phase 5 build blocking
reports/                         # Generated output (gitignored)
```

## MVP flow

```text
Self-hosted Runner
        ↓
OWASP ZAP
        ↓
GitHub Artifact
        ↓
GitHub Issue (+ optional Jira)
```

S3 is **not** required for MVP. Add it when audit retention or multi-scanner evidence storage is needed.

## Self-hosted runner

Label the runner:

- `self-hosted`
- `security`
- `dast`

Requirements: Docker, Python 3, network access to staging/pre-prod targets, outbound GitHub (and optional Jira/AWS).

Reference: [Choosing the runner for a job](https://docs.github.com/en/actions/how-tos/write-workflows/choose-where-workflows-run/choose-the-runner-for-a-job)

## Configure targets

Edit `targets.yaml`. Developers provide each target once:

```yaml
targets:
  - name: customer-app-staging
    enabled: true
    url: https://staging.example.com
    owner: team-customer
    severity_gate: high
```

Set `enabled: true` to include a target in the scan matrix.

## ZAP rules

`zap/rules.tsv` starts with header checks at `WARN`. Anti-clickjacking is `IGNORE`. The workflow passes `-I` so warnings do not fail the build.

## Run the workflow

1. Open **Actions** → **Central OWASP ZAP DAST**
2. Click **Run workflow**

Or wait for the weekly schedule (Monday 03:00 UTC).

## Optional integrations

| Setting | Purpose |
| --- | --- |
| `vars.JIRA_ENABLED=true` + Jira secrets | Create Jira tickets |
| `vars.JIRA_PROJECT_KEY` | Jira project (default: `VULNER`) |
| `vars.DAST_REPORTS_BUCKET` | Upload reports to S3 (OIDC role) |
| `vars.ZAP_BLOCK_ON_HIGH=true` | Phase 5: fail on High+ findings |

### Jira secrets

- `JIRA_BASE_URL`
- `JIRA_EMAIL`
- `JIRA_API_TOKEN`

## Phased rollout

| Phase | Mode | Build blocking |
| --- | --- | --- |
| 1 | Manual baseline scan | No |
| 2 | Weekly scheduled scans | No |
| 3 | Jira tickets for Medium+ | No |
| 4 | Authenticated scan | No |
| 5 | Block Critical/High confirmed | Yes (`ZAP_BLOCK_ON_HIGH`) |

## Developer involvement

Security team owns: repo, `targets.yaml`, ZAP rules, schedule, reports, ticketing, risk acceptance.

Developers provide: staging URL, test credentials, owner/team name, false-positive feedback.

## Local validation

```bash
python3 -m pip install -r requirements.txt
python3 scripts/build-zap-matrix.py
chmod +x scripts/run-zap.sh
./scripts/run-zap.sh fgrp-fr-staging https://stag-fr.fgrp.net
```

## References

- [ZAP baseline scan (Docker)](https://www.zaproxy.org/docs/docker/baseline-scan/)
- [Wiz CLI](https://www.wiz.io/lp/wiz-cli)
