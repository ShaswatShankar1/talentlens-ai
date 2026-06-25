from typing import Dict, Any
from .parser import extract_text_from_file
from .extractor import extract_all
from .embedder import get_embedding
from .matcher import run_evaluation
from .explainability import generate_explanation
from .fraud_detector import analyze_fraud_and_stability
from .generator import generate_interview_questions, generate_resume_improvements

def process_resume_pipeline(file_path: str, job_details: Dict[str, Any]) -> Dict[str, Any]:
    """
    Orchestrates the entire NLP & AI Resume screening pipeline.
    
    Flow:
      1. Extract & Clean Text
      2. Run Information Extraction (NER, Skills, Experience, Education, Certifications)
      3. Generate Resume Embeddings (for Vector DB storage)
      4. Calculate Semantic Similarity, Match Scores & Leaderboard rankings
      5. Analyze career timeline details (Fraud risk, Job Hopping, Gaps)
      6. Synthesize explainable selection/rejection arguments and confidence
      7. Generate tailored interview questions & STAR resume rewrite advice
      
    Returns a unified, highly detailed evaluation payload.
    """
    # 1. Text Extraction & Cleaning
    cleaned_text = extract_text_from_file(file_path)
    
    # 2. Information Extraction
    parsed_candidate = extract_all(cleaned_text)
    
    # 3. Generate Overall Resume Embedding (from parsed text or full text)
    # We combine candidate's name, skills, and titles to create a rich semantic profile for the vector DB
    flat_skills = []
    for s_list in parsed_candidate.get("skills", {}).values():
        flat_skills.extend(s_list)
        
    roles = [r.get("title", "") for r in parsed_candidate.get("experience", [])]
    
    profile_summary = f"{parsed_candidate.get('personal_info', {}).get('name', '')} is a skilled professional. " \
                      f"Skills: {', '.join(flat_skills)}. " \
                      f"Experience: {', '.join(roles)}. " \
                      f"Text: {cleaned_text[:500]}" # Capture first 500 chars of resume
                      
    resume_embedding = get_embedding(profile_summary)
    
    # 4. Semantic Match Scoring
    matching_result = run_evaluation(parsed_candidate, job_details)
    
    # 5. Explainability Synthesis
    explanation_result = generate_explanation(matching_result, job_details)
    
    # 6. Fraud & Career Stability Analysis
    fraud_result = analyze_fraud_and_stability(parsed_candidate)
    
    # 7. AI Content Generation (Interviews & Improvements)
    interview_questions = generate_interview_questions(parsed_candidate, job_details)
    resume_improvements = generate_resume_improvements(parsed_candidate, job_details)
    
    # 8. Assemble Consolidated Payload
    return {
        "candidate_data": parsed_candidate,
        "resume_embedding": resume_embedding,
        "ats_score": matching_result.get("ats_score", 0.0),
        "fit_score": matching_result.get("fit_score", 0.0),
        "breakdown": matching_result.get("breakdown", {}),
        "skills_matching": matching_result.get("skills_matching", {}),
        "experience_metrics": matching_result.get("experience_metrics", {}),
        "recommendation": explanation_result.get("recommendation", "Review"),
        "confidence": explanation_result.get("confidence", 70.0),
        "explanation": {
            "strengths": explanation_result.get("strengths", []),
            "gaps": explanation_result.get("gaps", []),
            "summary": explanation_result.get("summary_paragraph", "")
        },
        "fraud_report": fraud_result,
        "interview_questions": interview_questions,
        "improvement_suggestions": resume_improvements
    }

if __name__ == "__main__":
    print("AI Engine Pipeline Orchestrator loaded successfully.")
