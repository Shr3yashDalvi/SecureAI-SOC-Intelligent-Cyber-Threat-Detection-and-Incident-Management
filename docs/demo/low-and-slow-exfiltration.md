# Research-Only Scenario — Low-and-Slow Exfiltration

**Status:** Research paper / future-work documentation only.

**Not part of the Version 1 live EMP-104 account-takeover demo.**

---

## Intent

A separate research scenario exploring gradual abnormal download behaviour that may stay below hard mass-download thresholds for longer periods, while still elevating behaviour and anomaly signals over time.

Suggested label:

```text
LOW_AND_SLOW_EXFILTRATION
```

---

## Relationship to Version 1

| Item | Live Version 1 ATO demo | Low-and-slow research |
| --- | --- | --- |
| Primary employee | EMP-104 | May reuse EMP-104 or another profile |
| Trigger style | Burst + unusual login + admin + mass confidential downloads | Gradual elevation over a longer window |
| Phase 2 | Schema only | Schema only |
| Implementation | Later detection/risk phases | Later / optional research track |

Keep this scenario out of the main Phase 3–SOC critical path until explicitly scheduled.

---

## Data foundation already available

- `security_events` with `occurred_at` windows
- `FILE_DOWNLOAD` / `SENSITIVE_FILE_ACCESS` / `MASS_FILE_DOWNLOAD` types
- `behaviour_profiles.average_daily_downloads`
- `risk_assessments` fields including optional risk-floor columns for future research policies

No detection, risk calculation, alerts or incidents are implemented for this scenario in Phase 2.
