# Phase 7 — Behaviour Engine

Behaviour score (0–100) measures deviation from baseline (hours, device, location,
download volume vs average daily, sensitive downloads, request rate).

Distinct from rules: unusual-but-under-threshold activity (low-and-slow) can raise
behaviour without triggering MASS_DOWNLOAD.

## LOW_AND_SLOW_EXFILTRATION

The low-and-slow scenario remains below the MASS_DOWNLOAD burst threshold, while
behaviour analysis produces a higher deviation score than normal activity.
Isolation Forest integration in a later phase will evaluate whether anomaly
detection improves detection of this unseen pattern.

Do **not** describe Phase 7 as detecting the low-and-slow attack.
