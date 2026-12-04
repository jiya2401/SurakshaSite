"""Transparent rule-based fusion baseline; thresholds are demo-only."""
def classify_context(person_in_zone: bool, equipment_state: str, gas_ppm: float):
    """Return an explainable event label, not a safety decision."""
    reasons = []
    if person_in_zone:
        reasons.append("person_observed_inside_defined_2d_zone")
    if equipment_state.upper() == "ACTIVE" and person_in_zone:
        reasons.append("equipment_state_is_active")
    # Demo trigger only; never treat 10 ppm as a real gas alarm threshold.
    if gas_ppm >= 10:
        reasons.append("illustrative_gas_value_at_or_above_demo_threshold")
    if person_in_zone and equipment_state.upper() == "ACTIVE":
        level = "HIGH_CONTEXT_PRIORITY"
    elif reasons:
        level = "REVIEW"
    else:
        level = "NO_DEMO_EVENT"
    return {"event_level": level, "reasons": reasons,
            "disclaimer": "Illustrative rule output; not a certified safety alarm."}
