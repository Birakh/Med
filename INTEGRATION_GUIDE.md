# MEDALLIONNET 2.2.1 integration guide

This bundle is built from the project files supplied in the conversation. It is not a verified checkout of `https://github.com/Birakh/Med` because live GitHub repository access was not available during preparation.

## Replace/update these existing files

- `main.py` — connect CLI commands to preflight, budget, execution guard, diagnostics, TLS inspection, reporting, and evidence storage.
- `config.yaml` — preserve the supplied 2.2 schema and add loopback lab and report/evidence paths.
- `requirements.txt` and `pyproject.toml` — declare bounded dependency ranges and Python >=3.10 metadata.
- `README.md` — update commands, architecture, safety boundaries, limitations, and installation instructions.
- `core/diagnostics.py` — use budgeted HTTP streaming and explicit DNS/connectivity results.
- `core/traffic_budget.py` — enforce request, DNS, connection, byte, and duration limits.
- `lab/mock_portal.py` — configurable port, loopback-only binding, no credential collection.
- `monitoring/preflight_warning.py` — show estimated activity and require explicit authorization confirmation.
- `reporting/report_generator.py` — create technical and management JSON reports.
- `behavior/user_profiles.py` — return defensive copies of profile definitions.
- `security/tls_audit.py` — perform certificate-verified TLS inspection.

## Add these files/directories

- `core/execution_guard.py` — cooperative stop and elapsed-time guard.
- `core/json_logging.py` — structured JSON-lines activity log.
- `reporting/evidence_store.py` — local SQLite assessment snapshots.
- `tests/` — regression tests for budgets, configuration, diagnostics, evidence, execution guard, lab, profiles, reporting, and scheduler.
- `.github/workflows/tests.yml` — CI test workflow.
- `.gitignore` — exclude local reports, evidence databases, caches, and virtual environments.
- `INTEGRATION_GUIDE.md` — this integration note.

The `__init__.py` package files and `reports/.gitkeep` are included in the bundle.

## Safe integration procedure

1. Create a branch and backup before copying files into your repository.
2. Extract this bundle and compare it with your working tree; do not overwrite local changes blindly.
3. Review `git diff` and `git diff --check`.
4. Create/activate a virtual environment and install `requirements.txt`.
5. Run `python -m compileall -q .` and `python -m pytest -q`.
6. Run `python main.py --help`; test the lab locally with `python main.py lab`.
7. Only then commit and push a feature branch, and open a pull request for review.

## Known limitations to retain in release notes

- The system DNS resolver may block and cannot be forcibly interrupted portably.
- HTTP body-byte accounting is not total wire-byte accounting.
- The scheduler is lab-only and is not wired into the external diagnostics workflow.
- Detection probability remains unknown/inconclusive without external monitoring evidence.
- SQLite evidence is local and not encrypted at rest; retention and export tooling are not implemented.
- This is not a complete ZTNA policy auditor or authentication tester.
