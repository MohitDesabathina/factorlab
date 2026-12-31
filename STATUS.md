# Development notes

GitHub records December 30, 2026 (UTC) as the creation date of this repository. Earlier commit dates include reconstructed milestones and cannot establish the original development timeline.

OpenAI Codex assisted with documentation and CI configuration. See the [workflow](.github/workflows/ci.yml) for the checks it runs and [GitHub Actions](https://github.com/MohitDesabathina/factorlab/actions/workflows/ci.yml) for results by commit. The [benchmark notes](BENCHMARK.md) describe the available measurements.

## Historical log

The entries below retain the original build notes. Pending tasks, local paths and packaging results reflect those runs. Some referenced files are outside this repository. Follow the [README](README.md) for current instructions.

# 12 · Building

Read the portfolio and approval row, verified the app was planned and completed the initial design self-review. Using an isolated environment with pinned runtime manifests.

## Estimator checkpoint

setup.bat online exited 0 with verified cached Python distribution and hash-locked wheels including statsmodels 0.15.0. python -m pytest -q exited 0 with seven tests in 31.92 s. Covered known premium, hand-calculated Bartlett HAC, BH adjustment, formation timing, ties, rank deficiency, monthly percentage conversion and SQLite revision, crash and corruption cases. scripts/measure.py exited 0 for 30 panels. scripts/audit.py exited 1 with one finding among 46 releases. Retain Pillow GHSA-rr9w-vmjp-9cg9 in review.

## Integrated verification

verify.bat full exited 0 with 8 tests, including tests/test_engine.py for the numerical model, tests/test_settings.py for SQLite failure handling and tests/test_ui.py for settings reload. scripts/browser.py launched run.bat twice, saved by keyboard and reopened the stored revision. Visually inspected light, dark and mobile screenshots from browser-zm8n0gcc. Default estimated monthly premium was 31.08 bp against a planted 30 bp.

## Next action

First clean online setup, fast and full passed. Offline setup passed and eight tests passed but the overall offline fast stage took 73.275 s against the 60 s gate. Release exited 1. Correction 1 adds installation-time binary compatibility checks and caches imported module bytecode, with unchanged tests and gate.

Run scripts/release.ps1 -Online -StageBase ../../.. and verify all source hashes. Queue an independent review after clean checks.
