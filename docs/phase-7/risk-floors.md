# Phase 7 — Risk Floors

Highest applicable floor wins:

| Threat | Floor |
| --- | --- |
| SUSPICIOUS_LOGIN | 55 |
| UNAUTHORIZED_ACCESS | 60 |
| BRUTE_FORCE | 65 |
| MASS_DOWNLOAD | 70 |
| POSSIBLE_DATA_EXFILTRATION | 80 |
| POSSIBLE_ACCOUNT_TAKEOVER | 91 |

`final = min(100, max(base, floor))`
