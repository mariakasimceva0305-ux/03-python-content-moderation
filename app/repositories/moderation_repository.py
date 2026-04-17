from sqlalchemy.orm import Session

from app.moderation.types import ModerationResult
from app.models.models import ModerationCheck, RuleHit


class ModerationRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_check(self, text: str, engine_type: str, result: ModerationResult):
        check = ModerationCheck(
            text=text,
            engine_type=engine_type,
            status=result.status,
            confidence=result.confidence,
            explanation=result.explanation,
            matched_rules=";".join(result.matched_rules),
        )
        self.db.add(check)
        self.db.flush()

        rule_hits: list[RuleHit] = []
        for rule_name in result.matched_rules:
            item = RuleHit(
                check_id=check.id,
                rule_name=rule_name,
                decision=result.status,
                message=f"Rule {rule_name} matched by {engine_type} engine",
            )
            rule_hits.append(item)
            self.db.add(item)

        self.db.commit()
        self.db.refresh(check)
        return check, rule_hits

    def list_checks(self):
        return self.db.query(ModerationCheck).order_by(ModerationCheck.created_at.desc()).all()

    def get_check(self, check_id: int):
        check = self.db.query(ModerationCheck).filter(ModerationCheck.id == check_id).first()
        if not check:
            return None
        return {
            "id": check.id,
            "text": check.text,
            "status": check.status,
            "engine_type": check.engine_type,
            "confidence": check.confidence,
            "matched_rules": check.matched_rules.split(";") if check.matched_rules else [],
            "explanation": check.explanation,
            "created_at": check.created_at,
            "rule_hits": [
                {
                    "id": hit.id,
                    "rule_name": hit.rule_name,
                    "decision": hit.decision,
                    "message": hit.message,
                }
                for hit in check.rule_hits
            ],
        }
