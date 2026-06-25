import uuid
from sqlalchemy import Column, String, Integer, Float, ForeignKey, DateTime, JSON, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from ..core.database import Base
from ..core.config import settings

# Attempt to load pgvector. Fall back to JSON representation if SQLite or package missing.
HAS_PGVECTOR = False
try:
    if not settings.DATABASE_URL.startswith("sqlite"):
        from pgvector.sqlalchemy import Vector
        HAS_PGVECTOR = True
except ImportError:
    pass

# Helper to determine UUID type based on DB engine
# SQLite does not support native UUID, so we use String as a fallback.
def get_uuid_type():
    if settings.DATABASE_URL.startswith("sqlite"):
        return String(36)
    return UUID(as_uuid=True)

class User(Base):
    __tablename__ = "users"
    
    id = Column(get_uuid_type(), primary_key=True, default=lambda: str(uuid.uuid4()) if settings.DATABASE_URL.startswith("sqlite") else uuid.uuid4())
    name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(50), nullable=False)  # 'admin', 'recruiter', 'candidate'
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    jobs_created = relationship("Job", back_populates="creator", cascade="all, delete-orphan")
    candidate_profile = relationship("Candidate", uselist=False, back_populates="user", cascade="all, delete-orphan")

class Job(Base):
    __tablename__ = "jobs"
    
    id = Column(get_uuid_type(), primary_key=True, default=lambda: str(uuid.uuid4()) if settings.DATABASE_URL.startswith("sqlite") else uuid.uuid4())
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    required_skills = Column(JSON, nullable=False)  # Stored as list of strings
    preferred_skills = Column(JSON, nullable=False) # Stored as list of strings
    experience_min = Column(Integer, nullable=False, default=0)
    experience_max = Column(Integer, nullable=False, default=0)
    education_required = Column(String(255), nullable=False, default="BS")
    
    if HAS_PGVECTOR:
        embedding = Column(Vector(384), nullable=True)
    else:
        embedding = Column(JSON, nullable=True)  # List of floats fallback
        
    created_by = Column(get_uuid_type(), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    creator = relationship("User", back_populates="jobs_created")
    evaluations = relationship("Evaluation", back_populates="job", cascade="all, delete-orphan")

class Candidate(Base):
    __tablename__ = "candidates"
    
    id = Column(get_uuid_type(), primary_key=True, default=lambda: str(uuid.uuid4()) if settings.DATABASE_URL.startswith("sqlite") else uuid.uuid4())
    user_id = Column(get_uuid_type(), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True)
    resume_url = Column(String(512), nullable=True)
    parsed_data = Column(JSON, nullable=True)  # Full parsed resume JSON
    
    if HAS_PGVECTOR:
        embedding = Column(Vector(384), nullable=True)
    else:
        embedding = Column(JSON, nullable=True)  # List of floats fallback
        
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="candidate_profile")
    evaluations = relationship("Evaluation", back_populates="candidate", cascade="all, delete-orphan")

class Evaluation(Base):
    __tablename__ = "evaluations"
    
    id = Column(get_uuid_type(), primary_key=True, default=lambda: str(uuid.uuid4()) if settings.DATABASE_URL.startswith("sqlite") else uuid.uuid4())
    candidate_id = Column(get_uuid_type(), ForeignKey("candidates.id", ondelete="CASCADE"), nullable=False)
    job_id = Column(get_uuid_type(), ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False)
    
    ats_score = Column(Float, nullable=False)
    fit_score = Column(Float, nullable=False)
    
    # Sub-scores
    skill_score = Column(Float, nullable=False, default=0.0)
    experience_score = Column(Float, nullable=False, default=0.0)
    project_score = Column(Float, nullable=False, default=0.0)
    education_score = Column(Float, nullable=False, default=0.0)
    certification_score = Column(Float, nullable=False, default=0.0)
    
    explanation = Column(JSON, nullable=False)             # Selection/rejection strengths & gaps
    confidence = Column(Float, nullable=False)              # AI Confidence %
    fraud_report = Column(JSON, nullable=True)              # Overlaps, job hopping, gaps
    interview_questions = Column(JSON, nullable=True)       # AI generated questions
    improvement_suggestions = Column(JSON, nullable=True)   # Resume rewrites
    
    status = Column(String(50), nullable=False, default="pending")  # 'pending', 'shortlisted', 'interviewing', 'rejected'
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    candidate = relationship("Candidate", back_populates="evaluations")
    job = relationship("Job", back_populates="evaluations")
