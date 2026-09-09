# Phase 6 — Rule Engine

Deterministic threats only (no ML):

```text
BRUTE_FORCE
SUSPICIOUS_LOGIN
UNAUTHORIZED_ACCESS
MASS_DOWNLOAD
POSSIBLE_DATA_EXFILTRATION
POSSIBLE_ACCOUNT_TAKEOVER
```

Defaults:

- BRUTE_FORCE: `failed_logins_5_min > 10`
- SUSPICIOUS_LOGIN: ≥2 of off-hours / unknown device / new location
- MASS_DOWNLOAD: `downloads_10_min >= 100`
- POSSIBLE_DATA_EXFILTRATION: mass + sensitive downloads ≥ threshold
- POSSIBLE_ACCOUNT_TAKEOVER: brute-force + successful login + suspicious login + serious post-login action

Rule score = min(sum contributions, 100).
