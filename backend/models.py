from pydantic import BaseModel, Field


class FailureEvent(BaseModel):

    event_id: str = Field(description="Unique identifier for the failure event")
    timestamp: str = Field(description="Timestamp when the failure was detected")
    service_name: str = Field(
        description="Name of the service where the failure occurred"
    )
    error_type: str = Field(description="Type of error that occurred")
    message: str = Field(description="Detailed message about the failure event")
    severity: str = Field(description="Severity level of the failure event")
