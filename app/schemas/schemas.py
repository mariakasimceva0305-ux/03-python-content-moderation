from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class CheckRequest(BaseModel):
    text: str = Field(min_length=3, max_length=1500)
    engine_type: Literal["procedural", "oop"]


class CheckResponse(BaseModel):
    id: int
    status: str
    engine_type: str
    confidence: float
    matched_rules: list[str]
    explanation: str
    created_at: datetime


class RuleHitResponse(BaseModel):
    id: int
    rule_name: str
    decision: str
    message: str


class CheckDetailsResponse(CheckResponse):
    text: str
    rule_hits: list[RuleHitResponse]
