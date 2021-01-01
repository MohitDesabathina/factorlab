# FactorLab · synthetic panel research

Use Python, statsmodels, pandas and Streamlit. Build synthetic monthly stock panels with known factor loadings and configurable value premia. No live assets, market performance claims or investment signals. No French data bundled or downloaded. Users may supply a local monthly factor text CSV obtained separately from the French library. This replaces the simulated common shocks only. The stock panel stays synthetic.

## Acceptance criteria

1. Form signals at month t and returns at t+1. Simulate fixed true market, size and value loadings and return disturbances independent of the current innovations. Generate value scores with month-to-month persistence. Keep intercept and factor units explicit. Construct an equal-weight high-minus-low spread on the synthetic signal, show all ten deciles and rank IC. Prevent look-ahead and use deterministic tie handling.
2. Fit three-factor excess-return time series OLS with intercept and HAC uncertainty using statsmodels. Run cross-sectional regressions each month using the known exposures and the signal. Estimate time averages with Newey-West errors, report lag and number of periods, and compare to the planted signal premium. Flag rank-deficient inputs. Verify HAC on an independent hand calculation and planted coefficient recovery.
3. Evaluate a family of signal and placebo IC series, apply Benjamini–Hochberg adjustment across the declared family, display raw and corrected values and avoid overclaiming discovery. Test deterministic generation, no future leakage, finite outputs, shape errors, missing values and unsupported CSV units.
4. Local Streamlit dashboard supports saved synthetic controls, charts, diagnostics and export. Reject malformed inputs, retain no raw uploads on disk, and exclude local files from packages. Check SQLite revisions, concurrent settings updates, interrupted commits, keyboard navigation, actual launcher restart, light and dark screenshots and narrow screens.
5. Pin runtime and wheel hashes, audit dependencies and document limitations. Run populated benchmarks, fast verification under 60 seconds and full Windows verification in clean online/offline accented paths. Supply macOS scripts and declare runtime support accurately.

## Self-review

Regression on generated returns demonstrates estimator behavior only. Known exposures avoid noise from an undocumented first-stage beta estimator. Lagged formation and independent checks matter more than a high t statistic. French factor columns are in percentage points and converted exactly once. Missing months cannot silently become adjacent periods.
