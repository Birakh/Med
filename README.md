# MEDALLIONNET 2.2.1

Modular network diagnostics and a loopback-only captive-portal lab. This release integrates the supplied 2.2 configuration schema with the existing diagnostics, profiles, traffic budgets, preflight assessment, monitoring evidence, TLS inspection, and reporting modules.

## Supported Python

- Python 3.10 or newer is declared by the package metadata.
- Python 3.14 is the recommended development baseline for this project.
- The included CI workflow tests Python 3.14 and 3.15; treat compatibility as confirmed only after the workflow passes in your GitHub repository.

## Project layout

```text
medallionnet/
├── main.py
├── config.yaml
├── requirements.txt
├── core/                 # diagnostics, budget, execution guard, JSON logging
├── security/             # TLS inspection
├── behavior/             # profiles and lab-only scheduler
├── monitoring/           # preflight and observation metrics
├── reporting/            # JSON reports and SQLite evidence store
├── lab/                  # loopback-only mock captive portal
├── tests/
├── reports/
└── .github/workflows/    # Python 3.14/3.15 CI
```

## Install

Run MEDALLIONNET from the extracted source directory; this milestone does not publish a standalone wheel or install a global console command.

Linux/macOS:

```bash
cd medallionnet
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Windows PowerShell:

```powershell
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Commands

Run bounded diagnostics (the default preflight requires interactive confirmation):

```bash
python main.py diagnose
```

Explicitly confirm that the configured endpoint and TLS host are within your authorized scope (this flag is required for non-interactive execution):

```bash
python main.py diagnose --confirm
```

Override diagnostic targets, profile, or budget only when authorized:

```bash
python main.py diagnose --url https://connectivitycheck.gstatic.com/generate_204 --tls-host example.com --profile basic --budget low --confirm
```

Start the mock portal. It refuses non-loopback bind addresses:

```bash
python main.py lab
```

Then browse to `http://127.0.0.1:8765/portal`. The simulator never authenticates users and explicitly warns not to enter real credentials. Test its redirect with:

```bash
python main.py diagnose --url http://127.0.0.1:8765/generate_204 --tls-host example.com --confirm
```

Run tests:

```bash
python -m pytest -q
```

## Safety and evidence

- Diagnostics are bounded by request, DNS, connection, response-body byte, timeout, and cooperative total-duration limits from `config.yaml`. These checks make network requests; they are low-impact diagnostics, not strictly passive observation.
- HTTP redirects and status codes are observations only; they do not prove authentication success.
- TLS verification uses the platform trust store and hostname verification. Certificate details are reported only after successful verification.
- The mock portal binds only to loopback and accepts no credentials. Query strings and URL fragments are stripped from stored assessment metadata to reduce accidental token disclosure.
- Ctrl+C stops the current CLI operation at the next interruptible point. The execution guard checks stop state and total duration between operations; it cannot forcibly interrupt every blocking OS resolver call.
- JSON activity events are written to `reports/events.jsonl`; diagnostic output is written to `reports/latest.json` and optionally `reports/management/management_latest.json`. Each completed assessment is also stored in `reports/evidence.sqlite3` using parameterized SQLite statements.
- No detection probability is inferred from traffic volume. Monitoring outcomes remain `INCONCLUSIVE` until evidence is explicitly supplied.
- Do not use this tool against networks or services without explicit written authorization and a defined scope.

## Configuration

The supplied schema is retained and extended with `lab`, `reporting.event_log`, and `reporting.evidence_database`. `assessment.require_confirmation` is intentionally enforced and cannot be disabled; use `--confirm` for an explicit non-interactive approval. Traffic budget values are validated at runtime. Relative report paths are resolved relative to this project directory rather than the shell's current working directory.

## Known limitations

- DNS resolution uses the operating system resolver; its blocking call cannot be reliably cancelled on every platform. The DNS counter records MEDALLIONNET explicit lookups, not every resolver operation performed internally by HTTPX or the operating system. The byte limit measures decoded HTTP response-body bytes, not headers, TLS records, or total wire traffic.
- Gateway discovery relies on native routing utilities and may return `Not found` where they are absent or permissions differ.
- This milestone is diagnostics plus a mock portal, not a full ZTNA policy auditor, browser automation suite, packet capture engine, or authentication tester.
- The scheduler is deliberately limited to local lab actions; it is not a traffic-shaping or detection-evasion facility.
- Playwright, Scapy, credential vault integration, and advanced ZTNA policy validation are not implemented in this milestone. The SQLite store records assessment snapshots locally and applies best-effort owner-only file permissions on POSIX systems, but does not yet provide retention policies, encryption-at-rest, or a query/export interface. Windows ACLs should be reviewed separately.

## Dependency policy

Dependencies use bounded compatible version ranges rather than pinning to a single patch release. Install with `python -m pip install -r requirements.txt`, then run the test suite in the target interpreter. The test run in this bundle was performed with the versions installed in the validation environment; it does not certify every possible version allowed by these ranges.

## Publish to your GitHub repository

This bundle is prepared for an existing repository. After extracting it over a backup/branch of your project, review the diff and run:

```bash
git status
git diff --check
git switch -c feat/medallionnet-2.2.1
git add -A
git commit -m "Integrate MEDALLIONNET 2.2.1 diagnostics and evidence"
git push -u origin feat/medallionnet-2.2.1
```

The included `.github/workflows/tests.yml` runs the regression suite on Python 3.14 and 3.15 for pushes and pull requests. Review the workflow results before merging. Do not commit generated reports, SQLite databases, secrets, or real assessment evidence; `.gitignore` excludes these by default.
