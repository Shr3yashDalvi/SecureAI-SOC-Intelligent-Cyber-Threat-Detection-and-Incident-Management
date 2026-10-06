# SHAP Explainability

The runtime uses `shap.TreeExplainer` for the Random Forest. Each successful
prediction stores up to five leading factors with:

- feature name
- observed feature value
- signed contribution to the malicious-class prediction
- direction (`increases_attack_prediction` or
  `decreases_attack_prediction`)

The feature names follow the validated `RF_FEATURES` order. Explanations are
persisted with the prediction and displayed on alert and incident detail pages.

SHAP is an explainability technique, not a third model. Its values explain how
features contributed to this model prediction; they do not prove that a
feature caused real-world malicious activity.
