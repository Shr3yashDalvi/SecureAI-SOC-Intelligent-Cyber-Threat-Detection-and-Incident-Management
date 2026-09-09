# Research Scenario — Low-and-Slow Exfiltration

**Status:** Research / integration-test scenario. Not claimed as fully detected in Phase 7.

**Not part of the Version 1 live EMP-104 account-takeover demo path to Alerts/Incidents.**

---

## Intent

A separate research scenario exploring gradual abnormal download behaviour that may stay below hard mass-download thresholds for longer periods, while still elevating behaviour signals over time.

Suggested label:

```text
LOW_AND_SLOW_EXFILTRATION
```

---

## Phase 7 result (accurate wording)

The low-and-slow scenario remains below the MASS_DOWNLOAD burst threshold, while
behaviour analysis produces a higher deviation score than normal activity.
Isolation Forest integration in a later phase will evaluate whether anomaly
detection improves detection of this unseen pattern.

Phase 7 does **not** claim to detect the low-and-slow attack.

Validated test snapshot (SQLite pipeline tests):

```text
Downloads: 144
Max downloads / 10 min: 4
MASS_DOWNLOAD: NOT TRIGGERED
Normal behaviour score: 10.0
Low-and-slow behaviour score: 39.48
```

---

## Relationship to Version 1

| Item | Live Version 1 ATO demo | Low-and-slow research |
| --- | --- | --- |
| Primary employee | EMP-104 | May reuse EMP-104 or another profile |
| Trigger style | Burst + unusual login + admin + mass confidential downloads | Gradual elevation over a longer window |
| Rules | Six deterministic threats may fire | MASS_DOWNLOAD intentionally false |
| Behaviour | High PRE-ML contribution | Elevated vs baseline; not proof of exfiltration |
| Anomaly / ML | Not implemented | Isolation Forest later |

---

## Data foundation

- `security_events` with `occurred_at` windows
- `FILE_DOWNLOAD` / sensitive download features (`downloads_8h`, `sensitive_downloads_8h`)
- `behaviour_profiles.average_daily_downloads`
- PRE-ML `risk_assessments` (`ml_score` / `anomaly_score` remain NULL)

Alerts and incidents are not created for this scenario in Phases 5–7.
