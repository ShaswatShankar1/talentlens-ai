from typing import Dict, Any, List, Tuple
from datetime import datetime
import re

def parse_date(date_str: str) -> datetime:
    """
    Helper to parse a date string (e.g. 'Jan 2020', '2019', 'Present') to a datetime object.
    Returns datetime(year, month, 1). Defaults to datetime.now() for 'Present'.
    """
    month_map = {
        "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
        "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12
    }
    
    date_str = date_str.strip().lower()
    
    if "present" in date_str or "current" in date_str or not date_str:
        return datetime.now()
        
    # Extract year
    year_match = re.search(r"\b(19\d{2}|20\d{2})\b", date_str)
    year = int(year_match.group(1)) if year_match else datetime.now().year
    
    # Extract month
    month = 1
    for m_name, m_val in month_map.items():
        if m_name in date_str:
            month = m_val
            break
            
    try:
        return datetime(year, month, 1)
    except ValueError:
        return datetime(year, 1, 1)

def extract_timeline_periods(experience: List[Dict[str, Any]]) -> List[Tuple[datetime, datetime, str, str]]:
    """
    Extracts start and end dates for each job, along with company and title.
    Returns a sorted list of tuples: (start_date, end_date, company, title).
    """
    periods = []
    month_map = {
        "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
        "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12
    }
    
    for job in experience:
        duration_str = job.get("duration", "")
        company = job.get("company", "Company")
        title = job.get("title", "Role")
        
        # Standard date range parsing
        date_range_pattern = r"\b((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*[\s-]*\d{4}|\d{4})[\s-]*(?:to|-|until)[\s-]*(Present|(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*[\s-]*\d{4}|\d{4})\b"
        match = re.search(date_range_pattern, duration_str, re.IGNORECASE)
        
        if match:
            start_dt = parse_date(match.group(1))
            end_dt = parse_date(match.group(2))
            periods.append((start_dt, end_dt, company, title))
        else:
            # If we couldn't parse, check if we can parse at least a year
            years = re.findall(r"\b(19\d{2}|20\d{2})\b", duration_str)
            if len(years) >= 2:
                start_dt = datetime(int(years[0]), 1, 1)
                end_dt = datetime(int(years[1]), 1, 1)
                periods.append((start_dt, end_dt, company, title))
            elif len(years) == 1:
                start_dt = datetime(int(years[0]), 1, 1)
                end_dt = start_dt  # Single year spot
                periods.append((start_dt, end_dt, company, title))
                
    # Sort periods by start date
    periods.sort(key=lambda x: x[0])
    return periods

def analyze_fraud_and_stability(parsed_candidate: Dict[str, Any]) -> Dict[str, Any]:
    """
    Performs career timeline analytics: overlaps, gaps, job-hopping, and skill inflation.
    """
    experience = parsed_candidate.get("experience", [])
    skills = parsed_candidate.get("skills", {})
    projects = parsed_candidate.get("projects", [])
    
    flat_skills = []
    for s_list in skills.values():
        flat_skills.extend(s_list)
        
    periods = extract_timeline_periods(experience)
    
    # 1. Detect Overlapping Employment (Timeline Fraud)
    overlaps = []
    for i in range(len(periods)):
        for j in range(i + 1, len(periods)):
            start_i, end_i, comp_i, title_i = periods[i]
            start_j, end_j, comp_j, title_j = periods[j]
            
            # If job J starts before job I ends
            # We allow up to 60 days of overlap (e.g. garden leave or transition period)
            overlap_days = (end_i - start_j).days
            
            # Also exclude if it's clearly a freelance, part-time, advisor, or internship role
            part_time_keywords = ["intern", "part-time", "freelance", "advisor", "consultant", "contractor"]
            is_part_time = any(pt in title_i.lower() or pt in title_j.lower() for pt in part_time_keywords)
            
            if overlap_days > 60 and not is_part_time:
                overlaps.append({
                    "role_1": f"{title_i} at {comp_i}",
                    "role_2": f"{title_j} at {comp_j}",
                    "overlap_months": round(overlap_days / 30.4, 1)
                })

    # 2. Detect Employment Gaps
    gaps = []
    for i in range(len(periods) - 1):
        _, end_i, comp_i, title_i = periods[i]
        start_next, _, comp_next, title_next = periods[i + 1]
        
        gap_days = (start_next - end_i).days
        if gap_days > 90:  # Gap of more than 3 months
            gap_months = round(gap_days / 30.4, 1)
            
            # Formulate possible explanations
            explanation = "Upskilling or personal career transition."
            if gap_months > 12:
                explanation = "Extended career break, potential sabbatical, higher education, or entrepreneurial venture."
                
            gaps.append({
                "after_role": f"{title_i} at {comp_i}",
                "before_role": f"{title_next} at {comp_next}",
                "gap_months": gap_months,
                "explanation": explanation
            })

    # 3. Job Hopping & Stability Index
    total_companies = len(set(p[2] for p in periods))
    total_tenure_months = 0
    for start, end, _, _ in periods:
        total_tenure_months += max(1, (end - start).days / 30.4)
        
    avg_tenure_months = round(total_tenure_months / len(periods), 1) if periods else 0.0
    
    stability_score = 100.0
    stability_status = "High Stability"
    
    if len(periods) >= 3:
        if avg_tenure_months < 12:
            stability_score = 45.0
            stability_status = "High Mobility (Job Hopping Risk)"
        elif avg_tenure_months < 18:
            stability_score = 70.0
            stability_status = "Moderate Stability"
        elif avg_tenure_months > 36:
            stability_score = 95.0
            stability_status = "Excellent Stability"
    else:
        # Limited history, base stability on average tenure of available jobs
        if avg_tenure_months < 12 and len(periods) > 0:
            stability_score = 60.0
            stability_status = "Moderate Mobility"
            
    # 4. Skill Inflation Detection
    # If candidate has very little experience but lists an overwhelming number of skills
    total_years = total_tenure_months / 12
    skill_inflation = False
    skill_inflation_reason = None
    
    if total_years < 1.5 and len(flat_skills) > 20:
        skill_inflation = True
        skill_inflation_reason = f"High density of skills ({len(flat_skills)}) listed for entry-level profile ({total_years:.1f} years experience)."
    elif total_years < 3.0 and len(flat_skills) > 30:
        skill_inflation = True
        skill_inflation_reason = f"Suspicious number of skills ({len(flat_skills)}) for early-career profile ({total_years:.1f} years experience)."

    # 5. Duplicate/Template Project Descriptions
    suspicious_projects = []
    for proj in projects:
        desc = proj.get("description", "")
        # Check if description is too short, or has standard lorem ipsum, or is exact copy of skill list
        if len(desc.split()) < 5:
            suspicious_projects.append({
                "project_name": proj.get("name", "Project"),
                "reason": "Project description is extremely thin or missing details."
            })
        elif any(w in desc.lower() for w in ["lorem ipsum", "insert project description", "placeholder"]):
            suspicious_projects.append({
                "project_name": proj.get("name", "Project"),
                "reason": "Contains standard placeholder text."
            })

    # Compile Fraud Summary
    has_flags = len(overlaps) > 0 or skill_inflation or len(suspicious_projects) > 0
    risk_level = "Low"
    if len(overlaps) > 0:
        risk_level = "High"
    elif skill_inflation or len(suspicious_projects) > 0:
        risk_level = "Medium"
        
    return {
        "risk_level": risk_level,
        "has_flags": has_flags,
        "timeline_overlaps": overlaps,
        "employment_gaps": gaps,
        "stability": {
            "score": stability_score,
            "status": stability_status,
            "average_tenure_months": avg_tenure_months,
            "total_companies": total_companies
        },
        "skill_inflation": {
            "flagged": skill_inflation,
            "reason": skill_inflation_reason
        },
        "suspicious_projects": suspicious_projects
    }

if __name__ == "__main__":
    print("Fraud Detector module loaded successfully.")
