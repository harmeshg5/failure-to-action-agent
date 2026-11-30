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