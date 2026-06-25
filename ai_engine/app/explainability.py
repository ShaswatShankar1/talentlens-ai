from typing import Dict, Any, List

def generate_explanation(evaluation_result: Dict[str, Any], job_details: Dict[str, Any]) -> Dict[str, Any]:
    """
    Synthesizes a structured explanation for the AI's matching decision.
    Categorizes the candidate into a selection category and generates
    selection or rejection bullet points along with a confidence metric.
    """
    fit_score = evaluation_result.get("fit_score", 0.0)
    breakdown = evaluation_result.get("breakdown", {})
    skills_matching = evaluation_result.get("skills_matching", {})
    exp_metrics = evaluation_result.get("experience_metrics", {})
    
    # 1. Determine Selection/Rejection status recommendation
    # Thresholds:
    # >= 80%: Strong Match (Shortlist)
    # 65% - 79%: Interview / Review
    # < 65%: Rejection
    status = "Review"
    if fit_score >= 80:
        status = "Strong Match"
    elif fit_score >= 65:
        status = "Interview"
    else:
        status = "Rejected"
        
    # 2. Extract key metrics for explanation
    exact_count = len(skills_matching.get("exact_matches", []))
    semantic_count = len(skills_matching.get("semantic_matches", []))
    total_matched = exact_count + semantic_count
    total_req = total_matched + len(skills_matching.get("missing_skills", []))
    
    skill_pct = round((total_matched / total_req) * 100) if total_req > 0 else 0
    cand_years = exp_metrics.get("total_years_extracted", 0.0)
    req_min = exp_metrics.get("required_min", 0)
    
    # 3. Generate Selection Explanations (Strengths)
    strengths = []
    
    # Skills strength
    if skill_pct >= 80:
        strengths.append(f"Outstanding skill alignment with {skill_pct}% of required skills matched.")
    elif skill_pct >= 50:
        strengths.append(f"Strong core skill overlap: matched {total_matched} out of {total_req} requirements.")
        
    # Show semantic mapping highlights if any exist (e.g. tensorflow -> deep learning)
    sem_matches = skills_matching.get("semantic_matches", [])
    if sem_matches:
        top_sem = sem_matches[0]
        strengths.append(f"Demonstrated semantic expertise: system mapped '{top_sem['candidate_matched']}' to required '{top_sem['required']}' with {top_sem['similarity']}% similarity.")
        
    # Experience strength
    if cand_years >= req_min:
        strengths.append(f"Meets or exceeds experience requirement with {cand_years} years (required: {req_min}+ years).")
    else:
        # Close enough
        gap = req_min - cand_years
        if gap <= 1.5:
            strengths.append(f"Solid professional timeline showing {cand_years} years of active industry exposure.")
            
    # Project strength
    proj_score = breakdown.get("project_score", 0.0)
    if proj_score >= 75:
        strengths.append("High-impact portfolio containing complex, highly relevant technical projects matching the job domain.")
        
    # Education strength
    edu_score = breakdown.get("education_score", 0.0)
    if edu_score == 100:
        strengths.append(f"Educational requirements satisfied: holds relevant academic credentials matching the JD specification.")
        
    # Certifications strength
    cert_score = breakdown.get("certification_score", 0.0)
    if cert_score >= 90:
        strengths.append("Possesses professional industry certifications that reinforce practical skill application.")

    # 4. Generate Rejection/Improvement Explanations (Gaps / Weaknesses)
    gaps = []
    
    # Missing critical skills
    missing = skills_matching.get("missing_skills", [])
    if missing:
        top_missing = missing[:3]
        gaps.append(f"Missing critical technical requirements: {', '.join(top_missing)}.")
        
    # Experience gap
    if cand_years < req_min:
        gap = req_min - cand_years
        gaps.append(f"Experience gap: holds {cand_years} years of experience, which is {round(gap, 1)} years below the requested {req_min} years minimum.")
        
    # Project gap
    if proj_score < 55:
        gaps.append("Project portfolio lacks direct alignment or technical complexity related to the primary stack.")
        
    # Education gap
    if edu_score < 70:
        gaps.append(f"Academic mismatch: candidate's degree level is below the preferred '{job_details.get('education_required', 'BS')}' requirement.")

    # 5. Compute AI Confidence Score (0-100%)
    # Confidence is determined by how well the parsed data is complete, the size of the skills matching list,
    # and the alignment of the scores. E.g. we are more confident about clear strong matches or clear rejections.
    # Also, the more experience/project details extracted, the higher the confidence.
    base_confidence = 75.0
    
    # Adjust confidence up if there are multiple experience and project blocks (rich data)
    cand_experience_len = len(evaluation_result.get("skills_matching", {}).get("candidate_skills_extracted", []))
    if cand_experience_len > 8:
        base_confidence += 10
        
    # Extreme scores are easier to call with high confidence
    if fit_score >= 88 or fit_score <= 40:
        base_confidence += 8
    elif fit_score >= 60 and fit_score <= 75:
        # Ambiguous middle range has slightly lower confidence
        base_confidence -= 5
        
    # Cap between 50% and 98% (never 100% to represent AI probabilistic nature)
    confidence = max(50.0, min(98.0, base_confidence))
    
    return {
        "recommendation": status,
        "confidence": round(confidence, 1),
        "strengths": strengths,
        "gaps": gaps,
        "summary_paragraph": f"Candidate is evaluated as a '{status}' with a match score of {fit_score}%. " +
                            (f"Key highlights include: {'; '.join(strengths[:2])}." if strengths else "") +
                            (f" Primary concerns are: {'; '.join(gaps[:2])}." if gaps else "")
    }

if __name__ == "__main__":
    print("Explainability module loaded successfully.")
