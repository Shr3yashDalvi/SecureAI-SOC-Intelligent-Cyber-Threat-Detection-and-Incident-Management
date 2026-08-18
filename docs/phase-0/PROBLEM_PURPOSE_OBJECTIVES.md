# Problem, Purpose and Objectives

**Phase:** 0 — documentation only. These statements are frozen for Version 1.

---

## 1. Problem statement

Modern organisations generate large volumes of security-related application events such as login attempts, device changes, restricted-resource access and file downloads. Manually monitoring these events is inefficient and may delay detection of threats such as brute-force attacks, account takeover, unauthorised access and data exfiltration.

Security teams need a system that can:

- collect application security events in a consistent form;
- distinguish routine activity from suspicious patterns;
- combine deterministic rules with machine-learning and behaviour signals;
- produce a transparent risk score;
- create alerts and incidents only when warranted;
- support investigation, response recommendation and audit history.

Version 1 addresses this problem for a **demo company portal**, not for arbitrary enterprise networks.

---

## 2. Purpose

Build **SecureAI SOC**, an intelligent cyber threat detection and incident management prototype that:

1. uses the demo employee/company portal as a controlled **event source**;
2. analyses events with a cybersecurity rule engine, supervised ML (Random Forest), anomaly detection (Isolation Forest) and user-behaviour analysis;
3. calculates a combined prototype risk score;
4. generates **alerts** and **incidents** according to frozen policy;
5. lets analysts investigate, explain, and resolve cases, with sensitive response actions requiring approval or safe simulation.

The purpose is a **college prototype with real architecture**, not a claim that the system detects every cyber attack.

---

## 3. Objectives

### 3.1 Academic / project objectives

- Demonstrate a complete event → detection → risk → alert → incident path.
- Show modular separation of frontend, FastAPI backend, PostgreSQL and ML.
- Show that ML output is an input to risk scoring, not an automatic enforcement engine.
- Preserve audit history for investigation and reporting.

### 3.2 Version 1 functional objectives

- Authenticate users and enforce four frozen roles.
- Record the frozen Version 1 raw events from the demo portal.
- Detect the six frozen Version 1 threats.
- Display SOC views for events, alerts, incidents, explanations and reports.
- Support the official EMP-104 demonstration scenario.

### 3.3 Non-objectives for Version 1

- Replacing a commercial SIEM.
- Live packet capture or organisation-wide network IDS.
- Unsupervised discovery of novel APT campaigns beyond the frozen threat set.
- Fully automatic destructive response based solely on an ML score.

---

## 4. Success for the college prototype

Version 1 is successful if the team can demonstrate, with real pipeline data rather than a hard-coded fake result:

1. events are stored;
2. rules, ML, anomaly and behaviour signals are produced;
3. a combined risk score and band are calculated;
4. HIGH/CRITICAL policy creates alert/incident as designed;
5. an analyst can investigate and an admin can approve or simulate a response;
6. the incident can be resolved with audit history retained.

Model accuracy numbers are **not** a Phase 0 deliverable and must not be invented.
