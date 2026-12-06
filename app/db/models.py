from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime
from pgvector.sqlalchemy import Vector
from app.db.database import Base


class PRReview(Base):
    __tablename__ = "pr_reviews"

    id = Column(Integer, primary_key=True, index=True)
    repo_name = Column(String(255), index=True, nullable=False)
    pr_number = Column(Integer, index=True, nullable=False)
    status = Column(String(50), default="pending")
    summary = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class ProjectGuideline(Base):
    __tablename__ = "project_guidelines"

    id = Column(Integer, primary_key=True, index=True)
    repo_name = Column(String(255), index=True, nullable=False)
    rule_title = Column(String(255), nullable=False)
    content = Column(Text, nullable=False)
    embedding = Column(Vector(1536))
