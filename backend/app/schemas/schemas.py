from pydantic import BaseModel, EmailStr, Field
from typing import List, Dict, Any, Optional
from datetime import datetime
from uuid import UUID

# ==========================================
# AUTHENTICATION SCHEMAS
# ==========================================

class UserRegister(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=100)
    role: str = Field("candidate", pattern="^(admin|recruiter|candidate)$")

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str
    name: str
    email: str

class UserOut(BaseModel):
    id: Any
    name: str
    email: EmailStr
    role: str
    created_at: datetime
    
    class Config:
        from_attributes = True

# ==========================================
# JOB SCHEMAS
# ==========================================

class JobCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=255)
    description: str = Field(..., min_length=10)
    required_skills: List[str]
    preferred_skills: List[str]
    experience_min: int = Field(0, ge=0)
    experience_max: int = Field(0, ge=0)
    education_required: str = Field("BS", min_length=2)

class JobOut(BaseModel):
    id: Any
    title: str
    description: str
    required_skills: List[str]
    preferred_skills: List[str]
    experience_min: int
    experience_max: int
    education_required: str
    created_by: Any
    created_at: datetime
    
    class Config:
        from_attributes = True

# ==========================================
# CANDIDATE SCHEMAS
# ==========================================

class CandidateOut(BaseModel):
    id: Any
    user_id: Any
    resume_url: Optional[str] = None
    parsed_data: Optional[Dict[str, Any]] = None
    created_at: datetime
    
    class Config:
        from_attributes = True

# ==========================================
# EVALUATION SCHEMAS
# ==========================================

class EvaluationUpdateStatus(BaseModel):
    status: str = Field(..., pattern="^(pending|shortlisted|interviewing|rejected)$")

class EvaluationOut(BaseModel):
    id: Any
    candidate_id: Any
    job_id: Any
    ats_score: float
    fit_score: float
    skill_score: float
    experience_score: float
    project_score: float
    education_score: float
    certification_score: float
    explanation: Dict[str, Any]
    confidence: float
    fraud_report: Optional[Dict[str, Any]] = None
    interview_questions: Optional[List[Dict[str, Any]]] = None
    improvement_suggestions: Optional[Dict[str, Any]] = None
    status: str
    created_at: datetime
    candidate: Optional[Any] = None
    job: Optional[JobOut] = None
    
    class Config:
        from_attributes = True
