# Alert and Incident UI

Alerts and incidents keep the Phase 8 workflow and Phase 9 ML evidence.

Alert detail shows final risk, component scores, Random Forest/Isolation Forest
status, SHAP contribution language, and a linked incident.

Incident detail is the investigation showpiece: summary, risk evidence, ML
evidence, SHAP, attack timeline, workflow chips, notes, and recommended
actions. Sensitive actions still use confirmation dialogs and existing backend
authorization. The state machine is unchanged.
