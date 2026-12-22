from typing import Literal
from pydantic import BaseModel, Field


class AlertRequest(BaseModel):
    alert_id: str
    service: str
    raw_log: str


class TriageReport(BaseModel):
    severity: Literal["P1", "P2", "P3", "P4"] = Field(
        description="Incident severity based on production impact."
    )
    error_code: str = Field(
        description="Extracted error code or 'UNKNOWN' if none present."
    )
    probable_cause: str = Field(
        description="Concise technical root cause derived strictly from the raw log."
    )
    recommended_action: str = Field(
        description="Safe, read-only diagnostic step or remediation action."
    )
    citations: list[str] = Field(
        default_factory=list,
        description="Runbook filenames (e.g., nvme_degraded.md) used to ground this report.",
    )
    confidence: float = Field(
        description="Confidence score between 0.0 and 1.0."
    )