# Measurements

Run .venv/Scripts/python.exe scripts/measure.py with OPENBLAS_NUM_THREADS=1 and OMP_NUM_THREADS=1. See docs/raw.json for all sample durations, Python, NumPy and hardware metadata. Linear percentiles exclude startup and browser rendering.

30 seeded runs of 500 synthetic stocks and 240 months each, including ten rank tests and both regression stages. Median 268.69 ms, p95 447.68 ms, p99 464.48 ms. The benchmark used the original statsmodels API import before narrowing the import to OLS. Timing starts after imports.

The measurement script overwrites the [committed sample](docs/raw.json). Run it in a separate working copy to preserve the original measurements for comparison.
