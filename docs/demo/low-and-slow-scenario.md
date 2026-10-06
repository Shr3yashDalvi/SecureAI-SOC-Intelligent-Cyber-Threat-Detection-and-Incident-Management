# Low-and-Slow Exfiltration Benchmark

`LOW_AND_SLOW_EXFILTRATION` is an unseen held-out benchmark, not a supervised
Random Forest training scenario. It models approximately 15–20 downloads per
hour over eight hours while keeping each 10-minute count below the actual
Phase 6 MASS_DOWNLOAD threshold of 100.

Observed 30-row benchmark results:

- eight-hour downloads: 121–159
- maximum downloads per 10 minutes: 6
- MASS_DOWNLOAD triggers: 0
- ML Attack Score: mean 16.5167, range 0–58.5
- Anomaly Risk: mean/range 100
- Behaviour Score: mean 42.2382
- FULL weighted risk: mean 37.1166, range 30.9240–51.9475

The values are actual model outputs. Tests check contracts, ranges, rule
behaviour, and relative behaviour deviation; they do not force an anomaly score
above an arbitrary threshold.

The live 144-download integration scenario produced a maximum of 4 downloads
per 10 minutes, ML Attack Score 2.0, Anomaly Risk 78.4795, Behaviour Score
39.48, and Final Risk 26.2419 (`LOW`). This observed LOW result is accepted
as-is; no threshold, weight, score, or model output was manipulated to raise it.
