from src.safety_twin.fusion import classify_context

def test_person_in_zone_and_active_equipment():
    result = classify_context(True, "ACTIVE", 2.0)
    assert result["event_level"] == "HIGH_CONTEXT_PRIORITY"
    assert "equipment_state_is_active" in result["reasons"]

def test_no_event():
    result = classify_context(False, "INACTIVE", 1.0)
    assert result["event_level"] == "NO_DEMO_EVENT"

def test_demo_gas_threshold_is_explicitly_illustrative():
    result = classify_context(False, "INACTIVE", 12.0)
    assert result["event_level"] == "REVIEW"
    assert "Illustrative" in result["disclaimer"]
