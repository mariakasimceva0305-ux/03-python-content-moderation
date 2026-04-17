import re
from abc import ABC, abstractmethod
from collections import Counter

from app.moderation.types import ModerationResult


class Rule(ABC):
    name: str

    @abstractmethod
    def check(self, text: str) -> bool:
        pass


class BannedWordsRule(Rule):
    name = "banned_words"
    words = {"spam", "scam", "fraud"}

    def check(self, text: str) -> bool:
        lowered = text.lower()
        return any(word in lowered for word in self.words)


class TooShortRule(Rule):
    name = "too_short"

    def check(self, text: str) -> bool:
        return len(text.strip()) < 10


class TooLongRule(Rule):
    name = "too_long"

    def check(self, text: str) -> bool:
        return len(text) > 800


class RepeatedTokensRule(Rule):
    name = "repeated_tokens"

    def check(self, text: str) -> bool:
        counts = Counter(re.findall(r"\w+", text.lower()))
        return any(c >= 4 for c in counts.values())


class URLRule(Rule):
    name = "contains_url"

    def check(self, text: str) -> bool:
        return bool(re.search(r"https?://|www\.", text.lower()))


class OOPModerator:
    def __init__(self):
        self.rules: list[Rule] = [
            BannedWordsRule(),
            TooShortRule(),
            TooLongRule(),
            RepeatedTokensRule(),
            URLRule(),
        ]

    def moderate(self, text: str) -> ModerationResult:
        matched = [r.name for r in self.rules if r.check(text)]
        if "banned_words" in matched:
            status = "rejected"
        elif "contains_url" in matched or "repeated_tokens" in matched:
            status = "manual_review"
        else:
            status = "approved"
        confidence = 0.93 if status == "approved" else 0.58
        return ModerationResult(
            status=status,
            confidence=confidence,
            matched_rules=matched,
            explanation=f"oop engine matched: {', '.join(matched) if matched else 'none'}",
        )
