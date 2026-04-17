from datetime import datetime

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import relationship
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class ModerationCheck(Base):
    __tablename__ = "moderation_checks"

    id = Column(Integer, primary_key=True, index=True)
    text = Column(String, nullable=False)
    engine_type = Column(String, nullable=False)
    status = Column(String, nullable=False)
    confidence = Column(Float, nullable=False)
    explanation = Column(String, nullable=False)
    matched_rules = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    rule_hits = relationship("RuleHit", back_populates="check", cascade="all, delete-orphan")


class RuleHit(Base):
    __tablename__ = "rule_hits"

    id = Column(Integer, primary_key=True, index=True)
    check_id = Column(Integer, ForeignKey("moderation_checks.id"), nullable=False)
    rule_name = Column(String, nullable=False)
    decision = Column(String, nullable=False)
    message = Column(String, nullable=False)
    check = relationship("ModerationCheck", back_populates="rule_hits")
