from dataclasses import dataclass


@dataclass
class ModerationResult:
    status: str
    confidence: float
    matched_rules: list[str]
    explanation: str
