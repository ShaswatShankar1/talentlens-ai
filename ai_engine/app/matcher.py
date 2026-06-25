from typing import Dict, Any, List, Tuple
from .embedder import get_embedding, cosine_similarity

# Constants for weights in Job Fit Score
WEIGHT_SKILLS = 0.40
WEIGHT_EXPERIENCE = 0.25
WEIGHT_PROJECTS = 0.20
WEIGHT_EDUCATION = 0.10
WEIGHT_CERTIFICATIONS = 0.05

def calculate_years_experience(experience_list: List[Dict[str, Any]]) -> float:
    """
    Parses dates or durations in experience blocks to compute total years of experience.
    """
    import re
    from datetime import datetime
    
    total_months = 0
    month_map = {
        "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
        "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12
    }
    
    for job in experience_list:
        duration_str = job.get("duration", "")
        if not duration_str:
            continue
            
        # Look for dates in the format: Month Year - Month Year, or Month Year - Present, or Year - Year
        # E.g. "Jan 2020 - Dec 2022" or "2018 - Present"
        date_range_pattern = r"\b((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*[\s-]*\d{4}|\d{4})[\s-]*(?:to|-|until)[\s-]*(Present|(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*[\s-]*\d{4}|\d{4})\b"
        match = re.search(date_range_pattern, duration_str, re.IGNORECASE)
        
        start_date = None
        end_date = datetime.now()
        
        if match:
            start_str = match.group(1).strip()
            end_str = match.group(2).strip()
            
            # Parse start date
            start_year_match = re.search(r"\b(\d{4})\b", start_str)
            if start_year_match:
                start_year = int(start_year_match.group(1))
                start_month = 1
                for m_name, m_val in month_map.items():
                    if m_name in start_str.lower():
                        start_month = m_val
                        break
                try:
                    start_date = datetime(start_year, start_month, 1)
                except ValueError:
                    start_date = None
                    
            # Parse end date
            if end_str.lower() != "present":
                end_year_match = re.search(r"\b(\d{4})\b", end_str)
                if end_year_match:
                    end_year = int(end_year_match.group(1))
                    end_month = 1
                    for m_name, m_val in month_map.items():
                        if m_name in end_str.lower():
                            end_month = m_val
                            break
                    try:
                        end_date = datetime(end_year, end_month, 1)
                    except ValueError:
                        end_date = datetime.now()
            else:
                end_date = datetime.now()
                
            if start_date:
                diff = (end_date.year - start_date.year) * 12 + (end_date.month - start_date.month)
                total_months += max(0, diff)
        else:
            # Fallback check if it just contains a number of years, e.g. "3 years"
            year_number_match = re.search(r"\b(\d{1,2})\s*years?\b", duration_str, re.IGNORECASE)
            if year_number_match:
                total_months += int(year_number_match.group(1)) * 12
            else:
                # If no dates found, assume a default of 1.5 years per job entry to avoid zeroing out
                total_months += 18
                
    return round(total_months / 12, 1)

def match_skills_semantically(required_skills: List[str], candidate_skills: List[str]) -> Tuple[List[str], List[Dict[str, Any]], List[str], float]:
    """
    Compares required skills with candidate skills.
    Uses exact keyword matching and semantic embedding matching to catch synonyms/related concepts.
    Returns (exact_matches, semantic_matches, missing_skills, skill_score).
    """
    exact_matches = []
    semantic_matches = []
    missing_skills = []
    
    cand_skills_lower = [s.lower() for s in candidate_skills]
    
    # Pre-calculate embeddings for candidate skills to speed up
    cand_embeddings = {s: get_embedding(s) for s in candidate_skills}
    
    matched_cand_skills = set()
    
    for req in required_skills:
        req_lower = req.lower()
        
        # 1. Check exact match
        if req_lower in cand_skills_lower:
            exact_matches.append(req)
            # Find the original case skill
            orig_skill = candidate_skills[cand_skills_lower.index(req_lower)]
            matched_cand_skills.add(orig_skill)
            continue
            
        # 2. Check semantic match using embeddings
        req_emb = get_embedding(req)
        best_match_skill = None
        best_score = 0.0
        
        for cand_skill, cand_emb in cand_embeddings.items():
            sim = cosine_similarity(req_emb, cand_emb)
            if sim > best_score:
                best_score = sim
                best_match_skill = cand_skill
                
        # If similarity is high (e.g. PyTorch -> Deep Learning or CNN -> Computer Vision)
        if best_score >= 0.65:
            semantic_matches.append({
                "required": req,
                "candidate_matched": best_match_skill,
                "similarity": round(best_score * 100, 1)
            })
            matched_cand_skills.add(best_match_skill)
        else:
            missing_skills.append(req)
            
    # Calculate score: exact matches get 1.0, semantic matches get proportional weight, missing get 0
    total_req = len(required_skills)
    if total_req == 0:
        return [], [], [], 100.0
        
    score_sum = len(exact_matches) * 1.0
    for sem in semantic_matches:
        # Scale similarity from 0.65-1.0 to 0.5-0.9 score contribution
        sim_fraction = sem["similarity"] / 100.0
        score_sum += 0.4 + 0.5 * ((sim_fraction - 0.65) / 0.35)
        
    skill_score = min(100.0, (score_sum / total_req) * 100)
    return exact_matches, semantic_matches, missing_skills, round(skill_score, 1)

def evaluate_experience(candidate_years: float, req_min: int, req_max: int) -> float:
    """
    Evaluates years of experience.
    If years >= req_min, full marks.
    If years < req_min, deducts score proportionally.
    If years > req_max, slight over-qualification adjustment (90-95% score or full depending on preference).
    """
    if req_min == 0:
        return 100.0
        
    if candidate_years >= req_min:
        if candidate_years <= req_max or req_max == 0:
            return 100.0
        else:
            # Overqualified slightly: no penalty, but capping at 95% to highlight mismatch
            return 95.0
    else:
        # Under-experienced: scale score down
        ratio = candidate_years / req_min
        # Experience score starts at 20% and goes to 100%
        score = 20.0 + (ratio * 80.0)
        return round(max(0.0, score), 1)

def evaluate_projects(projects: List[Dict[str, Any]], job_desc: str) -> float:
    """
    Computes semantic similarity of candidate projects against the Job Description.
    """
    if not projects:
        return 50.0  # Baseline if no projects
        
    job_emb = get_embedding(job_desc)
    project_scores = []
    
    for proj in projects:
        proj_text = f"{proj.get('name', '')} {proj.get('description', '')} {' '.join(proj.get('technologies', []))}"
        proj_emb = get_embedding(proj_text)
        sim = cosine_similarity(job_emb, proj_emb)
        project_scores.append(sim)
        
    if not project_scores:
        return 50.0
        
    # Final project relevance: blend of the maximum project score and the average project score
    max_sim = max(project_scores)
    avg_sim = sum(project_scores) / len(project_scores)
    
    # Cosine similarities range from ~0.2 to ~0.8 for unrelated to highly related texts.
    # Map them to a 0-100 scale.
    # E.g. max similarity of 0.6+ is an outstanding project match.
    score = (max_sim * 0.7 + avg_sim * 0.3) * 100
    
    # Scale from [20, 80] similarity range to [0, 100] score range
    scaled_score = ((score - 20) / 60) * 100
    return round(min(100.0, max(0.0, scaled_score)), 1)

def evaluate_education(education: List[Dict[str, Any]], req_degree: str) -> float:
    """
    Compares candidate's education history against job's required degree.
    Degrees: PhD (3), MS (2), BS (1), High School (0).
    """
    degree_hierarchy = {
        "phd": 3, "doctor": 3,
        "ms": 2, "master": 2, "mtech": 2, "mba": 2,
        "bs": 1, "bachelor": 1, "btech": 1, "be": 1,
        "high school": 0, "diploma": 0, "unknown": 0
    }
    
    def get_rank(deg_name: str) -> int:
        deg_name_lower = deg_name.lower()
        for key, val in degree_hierarchy.items():
            if key in deg_name_lower:
                return val
        return 1  # Default to BS rank if they have some degree we don't recognize
        
    req_rank = get_rank(req_degree)
    if req_rank == 0:
        return 100.0
        
    max_cand_rank = 0
    for edu in education:
        cand_rank = get_rank(edu.get("degree", ""))
        if cand_rank > max_cand_rank:
            max_cand_rank = cand_rank
            
    if max_cand_rank >= req_rank:
        return 100.0
    elif max_cand_rank == req_rank - 1:
        return 70.0  # One level below (e.g. BS instead of MS)
    else:
        return 40.0  # Two levels below (e.g. High School instead of MS)

def evaluate_certifications(candidate_certs: List[Dict[str, Any]], preferred_skills: List[str]) -> float:
    """
    Evaluates certifications.
    Higher score if candidate holds certifications related to preferred skills or industry keywords.
    """
    if not candidate_certs:
        return 70.0  # Fair score even without certifications, certs are bonus
        
    cert_text = " ".join([c.get("name", "") for c in candidate_certs]).lower()
    match_count = 0
    
    for pref in preferred_skills:
        if pref.lower() in cert_text:
            match_count += 1
            
    # Base score of 80 if they have certifications.
    # Add bonus for matching preferred skills.
    score = 80.0 + (match_count * 10.0)
    return min(100.0, score)

def run_evaluation(parsed_candidate: Dict[str, Any], job_details: Dict[str, Any]) -> Dict[str, Any]:
    """
    Runs the comprehensive scoring engine and returns Job Fit and ATS Scores.
    """
    # 1. Skills Matching
    req_skills = job_details.get("required_skills", [])
    pref_skills = job_details.get("preferred_skills", [])
    
    # Flatten candidate skills from categorization list
    cand_skills_list = []
    for cat_skills in parsed_candidate.get("skills", {}).values():
        cand_skills_list.extend(cat_skills)
        
    exact_matches, semantic_matches, missing_skills, skill_score = match_skills_semantically(
        req_skills, cand_skills_list
    )
    
    # 2. Experience Evaluation
    experience = parsed_candidate.get("experience", [])
    candidate_years = calculate_years_experience(experience)
    req_min = job_details.get("experience_min", 0)
    req_max = job_details.get("experience_max", 0)
    exp_score = evaluate_experience(candidate_years, req_min, req_max)
    
    # 3. Projects Evaluation
    projects = parsed_candidate.get("projects", [])
    job_desc = f"{job_details.get('title', '')} {job_details.get('description', '')}"
    project_score = evaluate_projects(projects, job_desc)
    
    # 4. Education Evaluation
    education = parsed_candidate.get("education", [])
    req_degree = job_details.get("education_required", "BS")
    edu_score = evaluate_education(education, req_degree)
    
    # 5. Certification Evaluation
    certifications = parsed_candidate.get("certifications", [])
    cert_score = evaluate_certifications(certifications, pref_skills)
    
    # Calculate weighted Job Fit Score
    fit_score = (
        skill_score * WEIGHT_SKILLS +
        exp_score * WEIGHT_EXPERIENCE +
        project_score * WEIGHT_PROJECTS +
        edu_score * WEIGHT_EDUCATION +
        cert_score * WEIGHT_CERTIFICATIONS
    )
    fit_score = round(fit_score, 1)
    
    # Calculate ATS Score (Heuristic: weighted combination of layout completeness + keyword match + fit score)
    # Completeness checks
    completeness = 0.0
    if parsed_candidate.get("personal_info", {}).get("email"): completeness += 20
    if parsed_candidate.get("personal_info", {}).get("phone"): completeness += 20
    if experience: completeness += 20
    if education: completeness += 20
    if cand_skills_list: completeness += 20
    
    # ATS Score is 70% Job Fit Score + 30% Completeness
    ats_score = fit_score * 0.7 + completeness * 0.3
    ats_score = round(ats_score, 1)
    
    return {
        "ats_score": ats_score,
        "fit_score": fit_score,
        "breakdown": {
            "skill_score": skill_score,
            "experience_score": exp_score,
            "project_score": project_score,
            "education_score": edu_score,
            "certification_score": cert_score
        },
        "skills_matching": {
            "exact_matches": exact_matches,
            "semantic_matches": semantic_matches,
            "missing_skills": missing_skills,
            "candidate_skills_extracted": cand_skills_list
        },
        "experience_metrics": {
            "total_years_extracted": candidate_years,
            "required_min": req_min,
            "required_max": req_max
        }
    }

if __name__ == "__main__":
    print("Matcher module loaded successfully.")
