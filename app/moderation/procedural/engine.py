import re
from collections import Counter

from app.moderation.types import ModerationResult

BANNED_WORDS = {"spam", "scam", "fraud"}


def procedural_moderate(text: str) -> ModerationResult:
    lowered = text.lower()
    rules: list[str] = []

    if any(word in lowered for word in BANNED_WORDS):
        rules.append("banned_words")
    if len(text.strip()) < 10:
        rules.append("too_short")
    if len(text) > 800:
        rules.append("too_long")
    if re.search(r"https?://|www\.", lowered):
        rules.append("contains_url")

    tokens = re.findall(r"\w+", lowered)
    counts = Counter(tokens)
    if any(c >= 4 for c in counts.values()):
        rules.append("repeated_tokens")

    if "banned_words" in rules:
        status = "rejected"
    elif "contains_url" in rules or "repeated_tokens" in rules:
        status = "manual_review"
    else:
        status = "approved"
    confidence = 0.95 if status == "approved" else 0.6
    return ModerationResult(
        status=status,
        confidence=confidence,
        matched_rules=rules,
        explanation=f"procedural engine matched: {', '.join(rules) if rules else 'none'}",
    )
