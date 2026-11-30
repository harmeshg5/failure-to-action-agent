
from pydantic import BaseModel, Field
from typing import List
import os

from dotenv import load_dotenv
from openai import OpenAI

# Define structured output schema
class FailureAnalysis(BaseModel):
    root_cause: str
    evidence: List[str]
    recommended_steps: List[str]
    suggested_action: str
    risk_level: str
    requires_human_approval: bool
    confidence: float = Field(ge=0.0, le=1.0)


# Load environment variables
load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    raise ValueError("OPENAI_API_KEY is missing from .env")

client = OpenAI(api_key=api_key)


def analyze_failure(failure_event: dict) -> FailureAnalysis:

    prompt = f"""
You are an experienced Site Reliability Engineer (SRE).

Analyze the following system failure.

Failure details:
{failure_event}

Your responsibilities:
1. Identify the most likely root cause.
2. Explain the evidence.
3. Recommend troubleshooting steps.
4. Suggest a safe recovery action.
5. Assess the risk level.
6. Decide whether human approval is required.
7. Provide a confidence score between 0 and 1.

Safety rules:
- Never assume you have access to the real system.
- Do not claim that you have fixed or verified anything.
- Do not recommend destructive actions.
- Critical incidents must always require human approval.
- High-risk actions must require human approval.
- If uncertain, recommend investigation and escalation.
- Use only the information provided in the failure event.
- Never suggest executing recovery actions without authorization.

Return a structured analysis.
"""

    response = client.responses.parse(
        model="gpt-4o",
        input=[
            {
                "role": "system",
                "content": (
                    "You are a cautious SRE failure analysis assistant. "
                    "Analyze incidents carefully. You are advisory only. "
                    "You do not execute actions."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        text_format=FailureAnalysis
    )

    analysis = response.output_parsed

    if analysis is None:
        raise ValueError("OpenAI did not return a structured analysis.")

    return analysis
