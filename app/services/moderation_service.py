from app.moderation.oop.engine import OOPModerator
from app.moderation.procedural.engine import procedural_moderate
from app.moderation.types import ModerationResult


class MLModeratorAdapter:
    def predict(self, text: str) -> ModerationResult:
        return ModerationResult(
            status="manual_review",
            confidence=0.5,
            matched_rules=["ml_adapter_placeholder"],
            explanation="ML adapter is not connected yet.",
        )


class ModerationService:
    def __init__(self):
        self.oop = OOPModerator()
        self.ml_adapter = MLModeratorAdapter()

    def check(self, text: str, engine_type: str) -> ModerationResult:
        if engine_type == "procedural":
            return procedural_moderate(text)
        if engine_type == "oop":
            return self.oop.moderate(text)
        raise ValueError("unsupported engine")

    def rule_names(self) -> list[str]:
        return [
            "banned_words",
            "too_short",
            "too_long",
            "repeated_tokens",
            "contains_url",
        ]
