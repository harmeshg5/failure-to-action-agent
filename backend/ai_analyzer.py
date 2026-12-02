from pydantic import BaseModel, Field
from typing import List
import os

from dotenv import load_dotenv
from openai import OpenAI


class FailureAnalysis(BaseModel):
    root_cause: str
    evidence: List[str]
    recommended_steps: List[str]
    suggested_action: str
    risk_level: str
    requires_human_approval: bool
    confidence: float = Field(ge=0.0, le=1.0)


load_dotenv()


def analyze_failure(
    failure_event: dict,
    retrieved_sop: str = "",
) -> FailureAnalysis:
    """
    Analyze a failure using OpenAI.
    The API client is created only when this function is called.
    """

    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        raise ValueError("OPENAI_API_KEY is missing. Configure it in your .env file.")

    client = OpenAI(api_key=api_key)

    prompt = f"""
You are an experienced Site Reliability Engineer (SRE).

Analyze the following system failure:

{failure_event}

Retrieved troubleshooting guidance:
{retrieved_sop or "No relevant SOP guidance was retrieved."}

Provide:
1. The most likely root cause.
2. Supporting evidence.
3. Recommended troubleshooting steps.
4. A safe suggested action.
5. The risk level.
6. Whether human approval is required.
7. A confidence score between 0 and 1.

Safety rules:
- You are advisory only. Never claim to access or fix real systems.
- Do not recommend destructive actions.
- Critical and high-risk incidents must require human approval.
- Never recommend executing recovery actions without authorization.
- If uncertain, recommend investigation and escalation.

Return a structured analysis.
"""

    response = client.responses.parse(
        model="gpt-4o",
        input=[
            {
                "role": "system",
                "content": (
                    "You are a cautious SRE failure analysis assistant. "
                    "You provide advice only and never execute actions."
                ),
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
        text_format=FailureAnalysis,
    )

    analysis = response.output_parsed

    if analysis is None:
        raise ValueError("OpenAI did not return a structured analysis.")

    return analysis
