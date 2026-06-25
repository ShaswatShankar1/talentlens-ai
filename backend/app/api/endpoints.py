import os
import shutil
import uuid
from typing import List, Any, Dict
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, BackgroundTasks
from fastapi.security import OAuth2PasswordBearer
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
import jwt

from ..core.config import settings
from ..core.database import get_db
from ..core.security import get_password_hash, verify_password, create_access_token
from ..models import models
from ..schemas import schemas

# Import the AI Engine Pipeline
import sys
# Make sure AI engine can be imported (we are under talentlens-ai directory)
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../")))
from ai_engine.app.pipeline import process_resume_pipeline
from ai_engine.app.embedder import get_embedding

router = APIRouter()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_STR}/auth/login")

# ==========================================
# AUTHENTICATION DEPENDENCIES & HELPERS
# ==========================================

def get_current_user(db: Session = Depends(get_db), token: str = Depends(oauth2_scheme)) -> models.User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except jwt.PyJWTError:
        raise credentials_exception
        
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if user is None:
        raise credentials_exception
    return user

def require_role(allowed_roles: List[str]):
    """
    FastAPI dependency factory to restrict routes to specific user roles.
    """
    def dependency(user: models.User = Depends(get_current_user)):
        if user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Action forbidden for role: {user.role}. Allowed: {allowed_roles}"
            )
        return user
    return dependency

# ==========================================
# AUTH ENDPOINTS
# ==========================================

@router.post("/auth/register", response_model=schemas.UserOut)
def register(user_in: schemas.UserRegister, db: Session = Depends(get_db)):
    # Check if user already exists
    user = db.query(models.User).filter(models.User.email == user_in.email).first()
    if user:
        raise HTTPException(
            status_code=400,
            detail="A user with this email address already exists in the system."
        )
        
    hashed_password = get_password_hash(user_in.password)
    new_user = models.User(
        name=user_in.name,
        email=user_in.email,
        password_hash=hashed_password,
        role=user_in.role
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    # If the user is a candidate, initialize their candidate profile
    if new_user.role == "candidate":
        candidate = models.Candidate(
            user_id=new_user.id,
            resume_url=None,
            parsed_data=None,
            embedding=None
        )
        db.add(candidate)
        db.commit()
        
    return new_user

@router.post("/auth/login", response_model=schemas.Token)
def login(user_in: schemas.UserLogin, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == user_in.email).first()
    if not user or not verify_password(user_in.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incorrect email or password"
        )
        
    access_token = create_access_token(subject=user.id, role=user.role)
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "role": user.role,
        "name": user.name,
        "email": user.email
    }

# ==========================================
# JOB ENDPOINTS
# ==========================================

@router.post("/jobs", response_model=schemas.JobOut)
def create_job(
    job_in: schemas.JobCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_role(["recruiter", "admin"]))
):
    # Standardize job payload for embedding
    job_text = f"{job_in.title} {job_in.description} {' '.join(job_in.required_skills)}"
    job_emb = get_embedding(job_text)
    
    new_job = models.Job(
        title=job_in.title,
        description=job_in.description,
        required_skills=job_in.required_skills,
        preferred_skills=job_in.preferred_skills,
        experience_min=job_in.experience_min,
        experience_max=job_in.experience_max,
        education_required=job_in.education_required,
        embedding=job_emb,
        created_by=current_user.id
    )
    db.add(new_job)
    db.commit()
    db.refresh(new_job)
    return new_job

@router.get("/jobs", response_model=List[schemas.JobOut])
def list_jobs(db: Session = Depends(get_db)):
    return db.query(models.Job).all()

@router.get("/jobs/{id}", response_model=schemas.JobOut)
def get_job(id: str, db: Session = Depends(get_db)):
    job = db.query(models.Job).filter(models.Job.id == id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job

# ==========================================
# RESUME & AI PIPELINE ENDPOINTS
# ==========================================

def run_resume_pipeline_background(file_path: str, candidate_id: str, job_id: str, db_session_maker):
    """
    Runs the full NLP parser and AI evaluation in the background.
    Tolerates session lifecycles by managing its own session block.
    """
    db = db_session_maker()
    try:
        candidate = db.query(models.Candidate).filter(models.Candidate.id == candidate_id).first()
        job = db.query(models.Job).filter(models.Job.id == job_id).first()
        
        if not candidate or not job:
            print(f"Candidate {candidate_id} or Job {job_id} missing in background worker.")
            return
            
        # Formulate job details for the AI engine
        job_details = {
            "title": job.title,
            "description": job.description,
            "required_skills": job.required_skills,
            "preferred_skills": job.preferred_skills,
            "experience_min": job.experience_min,
            "experience_max": job.experience_max,
            "education_required": job.education_required
        }
        
        # Execute the AI pipeline
        pipeline_result = process_resume_pipeline(file_path, job_details)
        
        # Update Candidate profile with parsed details and embedding
        candidate.parsed_data = pipeline_result["candidate_data"]
        candidate.embedding = pipeline_result["resume_embedding"]
        db.add(candidate)
        
        # Create or update Evaluation record
        evaluation = db.query(models.Evaluation).filter(
            models.Evaluation.candidate_id == candidate_id,
            models.Evaluation.job_id == job_id
        ).first()
        
        breakdown = pipeline_result["breakdown"]
        
        if evaluation:
            evaluation.ats_score = pipeline_result["ats_score"]
            evaluation.fit_score = pipeline_result["fit_score"]
            evaluation.skill_score = breakdown["skill_score"]
            evaluation.experience_score = breakdown["experience_score"]
            evaluation.project_score = breakdown["project_score"]
            evaluation.education_score = breakdown["education_score"]
            evaluation.certification_score = breakdown["certification_score"]
            evaluation.explanation = pipeline_result["explanation"]
            evaluation.confidence = pipeline_result["confidence"]
            evaluation.fraud_report = pipeline_result["fraud_report"]
            evaluation.interview_questions = pipeline_result["interview_questions"]
            evaluation.improvement_suggestions = pipeline_result["improvement_suggestions"]
            evaluation.status = "pending"
        else:
            evaluation = models.Evaluation(
                candidate_id=candidate_id,
                job_id=job_id,
                ats_score=pipeline_result["ats_score"],
                fit_score=pipeline_result["fit_score"],
                skill_score=breakdown["skill_score"],
                experience_score=breakdown["experience_score"],
                project_score=breakdown["project_score"],
                education_score=breakdown["education_score"],
                certification_score=breakdown["certification_score"],
                explanation=pipeline_result["explanation"],
                confidence=pipeline_result["confidence"],
                fraud_report=pipeline_result["fraud_report"],
                interview_questions=pipeline_result["interview_questions"],
                improvement_suggestions=pipeline_result["improvement_suggestions"],
                status="pending"
            )
        db.add(evaluation)
        db.commit()
        print(f"Successfully processed resume for Candidate {candidate_id} against Job {job_id}.")
    except Exception as e:
        print(f"Failed to process resume in background worker: {e}")
        db.rollback()
    finally:
        db.close()

@router.post("/resume/upload")
def upload_resume(
    background_tasks: BackgroundTasks,
    job_id: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_role(["candidate"]))
):
    # Validate job exists
    job = db.query(models.Job).filter(models.Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
        
    # Check candidate profile exists
    candidate = db.query(models.Candidate).filter(models.Candidate.user_id == current_user.id).first()
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate profile not found")
        
    # File validation (PDF, DOCX, TXT)
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in (".pdf", ".docx", ".doc", ".txt"):
        raise HTTPException(
            status_code=400,
            detail="Invalid file format. Only PDF, DOCX, and TXT are supported."
        )
        
    # Save file locally inside an 'uploads' directory
    uploads_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../uploads"))
    os.makedirs(uploads_dir, exist_ok=True)
    
    file_uuid = str(uuid.uuid4())
    saved_file_name = f"{file_uuid}{ext}"
    saved_file_path = os.path.join(uploads_dir, saved_file_name)
    
    try:
        with open(saved_file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Could not save file: {e}")
        
    # Save path in DB
    candidate.resume_url = f"/uploads/{saved_file_name}"
    db.add(candidate)
    db.commit()
    
    # Trigger background evaluation using SQLAlchemy SessionLocal factory
    from ..core.database import SessionLocal
    background_tasks.add_task(
        run_resume_pipeline_background,
        saved_file_path,
        candidate.id,
        job.id,
        SessionLocal
    )
    
    return {
        "message": "Resume uploaded successfully. Semantic analysis has been triggered in the background.",
        "candidate_id": candidate.id,
        "job_id": job.id,
        "status_check_url": f"{settings.API_V1_STR}/analysis/{candidate.id}"
    }

# ==========================================
# EVALUATION & LEADERBOARD ENDPOINTS
# ==========================================

@router.get("/analysis/{candidate_id}", response_model=schemas.EvaluationOut)
def get_candidate_analysis(
    candidate_id: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    # Fetch evaluation
    evaluation = db.query(models.Evaluation).filter(
        models.Evaluation.candidate_id == candidate_id
    ).first()
    
    if not evaluation:
        raise HTTPException(
            status_code=404, 
            detail="Semantic analysis is still processing or does not exist for this candidate."
        )
        
    # Check permissions: Candidates can only view their own evaluations.
    if current_user.role == "candidate":
        cand_profile = db.query(models.Candidate).filter(models.Candidate.id == candidate_id).first()
        if not cand_profile or cand_profile.user_id != current_user.id:
            raise HTTPException(status_code=403, detail="Unauthorized to view this evaluation report.")
            
    # Include candidate profile information (blinded or unblinded depending on roles and query parameters)
    # By default, we retrieve it. The frontend handles the toggling of blinding,
    # but the API can also sanitize the name/details if hard compliance is requested.
    # For a full demonstration, we provide the parsed data.
    
    # We load candidate user details to return along with the response
    candidate = db.query(models.Candidate).filter(models.Candidate.id == candidate_id).first()
    user = db.query(models.User).filter(models.User.id == candidate.user_id).first()
    
    candidate_data = {
        "id": candidate.id,
        "user_id": candidate.user_id,
        "resume_url": candidate.resume_url,
        "parsed_data": candidate.parsed_data,
        "created_at": candidate.created_at,
        "name": user.name,
        "email": user.email
    }
    
    # Return evaluation with candidate data joined
    result = schemas.EvaluationOut.from_orm(evaluation)
    result.candidate = candidate_data
    return result

@router.get("/analysis/job/{job_id}", response_model=List[schemas.EvaluationOut])
def get_job_leaderboard(
    job_id: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_role(["recruiter", "admin"]))
):
    # Fetch evaluations for this job, sorted by fit score descending
    evaluations = db.query(models.Evaluation).filter(
        models.Evaluation.job_id == job_id
    ).order_by(models.Evaluation.fit_score.desc()).all()
    
    results = []
    for eval_rec in evaluations:
        candidate = db.query(models.Candidate).filter(models.Candidate.id == eval_rec.candidate_id).first()
        user = db.query(models.User).filter(models.User.id == candidate.user_id).first()
        
        candidate_data = {
            "id": candidate.id,
            "user_id": candidate.user_id,
            "resume_url": candidate.resume_url,
            "parsed_data": candidate.parsed_data,
            "created_at": candidate.created_at,
            "name": user.name,
            "email": user.email
        }
        
        res = schemas.EvaluationOut.from_orm(eval_rec)
        res.candidate = candidate_data
        results.append(res)
        
    return results

@router.put("/analysis/{id}/status", response_model=schemas.EvaluationOut)
def update_candidate_status(
    id: str,
    status_update: schemas.EvaluationUpdateStatus,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_role(["recruiter", "admin"]))
):
    evaluation = db.query(models.Evaluation).filter(models.Evaluation.id == id).first()
    if not evaluation:
        raise HTTPException(status_code=404, detail="Evaluation record not found")
        
    evaluation.status = status_update.status
    db.commit()
    db.refresh(evaluation)
    
    # Re-fetch candidate user details to return
    candidate = db.query(models.Candidate).filter(models.Candidate.id == evaluation.candidate_id).first()
    user = db.query(models.User).filter(models.User.id == candidate.user_id).first()
    candidate_data = {
        "id": candidate.id,
        "user_id": candidate.user_id,
        "resume_url": candidate.resume_url,
        "parsed_data": candidate.parsed_data,
        "created_at": candidate.created_at,
        "name": user.name,
        "email": user.email
    }
    
    res = schemas.EvaluationOut.from_orm(evaluation)
    res.candidate = candidate_data
    return res

# ==========================================
# REPORT ENDPOINTS (PDF/HTML Export)
# ==========================================

@router.get("/reports/{id}", response_class=HTMLResponse)
def get_html_report(
    id: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    # Fetch evaluation
    evaluation = db.query(models.Evaluation).filter(models.Evaluation.id == id).first()
    if not evaluation:
        raise HTTPException(status_code=404, detail="Evaluation record not found")
        
    candidate = db.query(models.Candidate).filter(models.Candidate.id == evaluation.candidate_id).first()
    job = db.query(models.Job).filter(models.Job.id == evaluation.job_id).first()
    cand_user = db.query(models.User).filter(models.User.id == candidate.user_id).first()
    
    # Render premium HTML report
    html_content = f"""
    <html>
    <head>
        <title>TalentLens AI Report - {cand_user.name}</title>
        <style>
            body {{ font-family: 'Helvetica Neue', Arial, sans-serif; color: #333; margin: 40px; line-height: 1.6; }}
            .header {{ border-bottom: 2px solid #6366f1; padding-bottom: 20px; margin-bottom: 30px; }}
            .title {{ font-size: 28px; color: #1e1b4b; font-weight: bold; margin: 0; }}
            .subtitle {{ font-size: 16px; color: #4f46e5; margin: 5px 0 0 0; }}
            .score-container {{ display: flex; gap: 20px; margin-bottom: 30px; }}
            .score-card {{ background: #f8fafc; border: 1px solid #e2e8f0; padding: 20px; border-radius: 8px; flex: 1; text-align: center; }}
            .score-val {{ font-size: 36px; font-weight: bold; color: #4f46e5; }}
            .section-title {{ font-size: 20px; color: #1e1b4b; margin-top: 30px; border-bottom: 1px solid #e2e8f0; padding-bottom: 5px; }}
            ul {{ padding-left: 20px; }}
            li {{ margin-bottom: 8px; }}
            .strength {{ color: #15803d; }}
            .gap {{ color: #b91c1c; }}
            .badge {{ display: inline-block; padding: 4px 12px; border-radius: 12px; font-size: 14px; font-weight: bold; text-transform: uppercase; }}
            .badge-shortlist {{ background-color: #dcfce7; color: #15803d; }}
            .badge-pending {{ background-color: #fef9c3; color: #a16207; }}
            .badge-rejected {{ background-color: #fee2e2; color: #b91c1c; }}
        </style>
    </head>
    <body>
        <div class="header">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <h1 class="title">TalentLens AI</h1>
                    <p class="subtitle">Candidate Resume Screening & Intelligence Report</p>
                </div>
                <div>
                    <span class="badge badge-{evaluation.status}">{evaluation.status}</span>
                </div>
            </div>
        </div>
        
        <h2>Candidate: {cand_user.name} ({cand_user.email})</h2>
        <h3>Target Job: {job.title}</h3>
        
        <div class="score-container">
            <div class="score-card">
                <div>ATS Match Score</div>
                <div class="score-val">{evaluation.ats_score}%</div>
            </div>
            <div class="score-card">
                <div>Job Fit Score</div>
                <div class="score-val">{evaluation.fit_score}%</div>
            </div>
            <div class="score-card">
                <div>AI Confidence</div>
                <div class="score-val">{evaluation.confidence}%</div>
            </div>
        </div>
        
        <h3 class="section-title">AI Evaluation Summary</h3>
        <p>{evaluation.explanation.get('summary', '')}</p>
        
        <h3 class="section-title">Strengths Highlighted</h3>
        <ul>
            {"".join([f"<li class='strength'>✓ {s}</li>" for s in evaluation.explanation.get('strengths', [])])}
        </ul>
        
        <h3 class="section-title">Identified Gaps</h3>
        <ul>
            {"".join([f"<li class='gap'>✗ {g}</li>" for g in evaluation.explanation.get('gaps', [])])}
        </ul>
        
        <h3 class="section-title">Custom Interview Questions</h3>
        <ol>
            {"".join([f"<li><strong>{q.get('topic')}:</strong> {q.get('question')}<br><small style='color: #64748b;'>Guideline: {q.get('ideal_answer_guideline')}</small></li>" for q in evaluation.interview_questions])}
        </ol>
        
        <h3 class="section-title">Employment Gap & Stability Analysis</h3>
        <p><strong>Job Stability Status:</strong> {evaluation.fraud_report.get('stability', {}).get('status', 'Unknown')}</p>
        <p><strong>Average tenure:</strong> {evaluation.fraud_report.get('stability', {}).get('average_tenure_months', 0)} months</p>
    </body>
    </html>
    """
    return html_content

@router.post("/reports/export/pdf")
def export_pdf_report(
    payload: Dict[str, str],
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    # Simulating a PDF exporter by generating the report metadata and returning a success message
    # In a real environment, libraries like ReportLab or WeasyPrint generate a raw PDF stream.
    evaluation_id = payload.get("evaluation_id")
    if not evaluation_id:
        raise HTTPException(status_code=400, detail="evaluation_id is required")
        
    evaluation = db.query(models.Evaluation).filter(models.Evaluation.id == evaluation_id).first()
    if not evaluation:
        raise HTTPException(status_code=404, detail="Evaluation record not found")
        
    # Return mock file download info
    return {
        "message": "PDF Report generated successfully.",
        "download_url": f"{settings.API_V1_STR}/reports/{evaluation_id}",
        "filename": f"talentlens_evaluation_{evaluation_id}.pdf"
    }
