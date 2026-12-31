# FactorLab

Estimate a known value premium in a synthetic stock panel using Fama–MacBeth regressions. Compare the estimated premium with the value planted in the generator, then set it to zero to examine false discoveries.

[Implementation](engine.py) · [Tests](tests/test_stability.py) · [Specification](SPEC.md) · [Screenshot](docs/light.png) · [CI runs](https://github.com/MohitDesabathina/factorlab/actions/workflows/ci.yml)

[Regression test](https://github.com/MohitDesabathina/factorlab/blob/daad98a5b71ddd68160d17adef81450145078ff5/tests/test_stability.py#L5) · Changing the final observation must leave all earlier rolling estimates unchanged.

> **Project history.** Published on GitHub in December 2026. The commit history includes reconstructed milestones. [Development notes](STATUS.md) explain the dates and the scope of the tests.

Signal stability compares the latest two complete non-overlapping windows of mean rank IC,
positive IC frequency and raw monthly high-minus-low spreads. The export keeps early months
blank until a full window is available. Month one is the first response period. Overlapping
rolling estimates share observations. Avoid interpreting a sign change as an independent test.
The panel holds the simulated universe fixed and omits trading costs.

## Local installation

On Windows x64 run setup.bat online then run.bat. Open http://127.0.0.1:8812/ and stop with Ctrl+C. Run verify.bat fast or verify.bat full. For macOS use sh setup.sh online, sh run.sh and sh verify.sh full. Both macOS targets are unverified and depend on compatible wheels. Full checks require Chrome and Node 24.22.3 on PATH for the DevTools pipe. No Node package installation is needed.

For offline setup copy .tools/cache/runtime and .tools/cache/wheels from a verified installation on the same platform into matching paths in a fresh extraction and pass offline to setup. Setup verifies the archive before extraction, builds a virtual environment and installs from a hash-locked wheel cache. Run the PowerShell 7 release script from the project directory with -Online for clean source checks. It retains fresh installations, stage logs and hashes under .runtime.

Only save synthetic settings. Settings live in .runtime/scenario.db. Keep the loopback server private. Anyone with local access can modify settings. If a save conflicts, reload before retrying. Preserve a damaged settings file and use a fresh directory for recovery.

## Experiment

The value score is standardized at formation. Return observations are next-month excess returns. Default settings plant 30 bp per month per unit score. Exposures are known, so estimated-beta uncertainty is excluded. Set the premium to zero for a null experiment. The rank IC is the Spearman correlation between score and next-month excess return. Compare the BH-adjusted discoveries against the raw p values.

Optional input is an uncompressed monthly French factor CSV with columns YYYYMM, Mkt-RF, SMB, HML and RF and contiguous rows in percent. Obtain your own file and load it via Experiment settings. RF is validated but unnecessary for simulated excess returns. The final requested months supply the three common factors. The application does not store or distribute the upload. Export includes only spread and rank IC.
