from backend.ai_analyzer import analyze_failure


sample_failure = {
    "event_id": "INC-TEST-001",
    "timestamp": "2026-11-25T10:00:00Z",
    "service_name": "PaymentService",
    "error_type": "DatabaseTimeout",
    "severity": "high",
    "message": (
        "Database connection pool timeout. "
        "Payment requests are failing with HTTP 503."
    )
}

def test_analyze_failure_requires_api_key(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "")

    try:
        analyze_failure(sample_failure)
    except ValueError as error:
        assert "OPENAI_API_KEY is missing" in str(error)
    else:
        raise AssertionError("Missing API key should raise ValueError")


def test_analyze_failure_returns_structured_analysis(monkeypatch):
    from backend.ai_analyzer import FailureAnalysis

    structured = FailureAnalysis(
        root_cause="Database connection pool timeout",
        evidence=["HTTP 503"],
        recommended_steps=["Check database connectivity"],
        suggested_action="Escalate to the DBA",
        risk_level="high",
        requires_human_approval=True,
        confidence=0.82,
    )

    class MockResponses:
        def parse(self, **kwargs):
            prompt = str(kwargs["input"])
            assert "Payment database timeout SOP" in prompt
            class MockResult:
                output_parsed = structured

            return MockResult()

    class MockClient:
        def __init__(self, api_key):
            assert api_key == "test-key"
            self.responses = MockResponses()

    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setattr("backend.ai_analyzer.OpenAI", MockClient)

    result = analyze_failure(
        sample_failure,
        retrieved_sop="Payment database timeout SOP",
    )

    assert result.root_cause == "Database connection pool timeout"
    assert result.risk_level == "high"


if __name__ == "__main__":
    analysis = analyze_failure(sample_failure)

    print("\n========== AI FAILURE ANALYSIS ==========")

    print("\nRoot Cause:")
    print(analysis.root_cause)

    print("\nEvidence:")
    for item in analysis.evidence:
        print(f"- {item}")

    print("\nRecommended Steps:")
    for step in analysis.recommended_steps:
        print(f"- {step}")

    print("\nSuggested Action:")
    print(analysis.suggested_action)

    print("\nRisk Level:")
    print(analysis.risk_level)

    print("\nHuman Approval Required:")
    print(analysis.requires_human_approval)

    print("\nConfidence:")
    print(analysis.confidence)

    print("\n======================================")