import pytest
import sys
import os

# Ensure AI Engine is in Python path for testing
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../ai-engine")))
from app.parser import clean_text
from app.extractor import extract_personal_info, extract_skills, extract_all
from app.embedder import get_embedding, cosine_similarity
from app.matcher import run_evaluation
from app.fraud_detector import analyze_fraud_and_stability

def test_text_cleaning():
    dirty_text = "John\r\n\n\n\nDoe   Developer \t Skill"
    cleaned = clean_text(dirty_text)
    assert "John\n\nDoe Developer Skill" in cleaned
    assert "\r" not in cleaned

def test_personal_info_extraction():
    resume_text = """
    Sarah Jenkins
    Email: sarah.j@gmail.com
    Phone: +1 555-019-2834
    GitHub: https://github.com/sarahj
    LinkedIn: https://linkedin.com/in/sarahjenkins
    San Francisco, CA
    """
    info = extract_personal_info(resume_text)
    assert info["name"] == "Sarah Jenkins"
    assert info["email"] == "sarah.j@gmail.com"
    assert info["phone"] == "+1 555-019-2834"
    assert info["github"] == "https://github.com/sarahj"
    assert info["linkedin"] == "https://linkedin.com/in/sarahjenkins"
    assert "San Francisco" in info["location"]

def test_skills_categorization():
    text = "Experienced in React, Next.js, Python, PostgreSQL, and Docker."
    skills = extract_skills(text)
    assert "React" in skills["frameworks"]
    assert "Next.js" in skills["frameworks"]
    assert "Python" in skills["programming_languages"]
    assert "PostgreSQL" in skills["databases"]
    assert "Docker" in skills["cloud_technologies"]

def test_embeddings_normalization():
    emb = get_embedding("Software Engineer specializing in React")
    assert len(emb) == 384
    # Vector should be normalized, so dot product with itself is roughly 1.0
    self_sim = cosine_similarity(emb, emb)
    assert pytest.approx(self_sim, 0.01) == 1.0

def test_semantic_ranking_evaluations():
    # Job requirements
    job = {
        "title": "React Engineer",
        "description": "Building client apps with React, Next.js, and TypeScript.",
        "required_skills": ["React", "Next.js", "TypeScript"],
        "preferred_skills": ["Zustand"],
        "experience_min": 3,
        "experience_max": 6,
        "education_required": "BS"
    }

    # Candidate A (Strong Match)
    cand_strong = {
        "personal_info": {"name": "John Doe"},
        "education": [{"degree": "Bachelor of Science in CS", "university": "Stanford"}],
        "experience": [{"title": "React Developer", "company": "Stripe", "duration": "Jan 2021 - Present (3 years)"}],
        "skills": {
            "programming_languages": ["TypeScript", "JavaScript"],
            "frameworks": ["React", "Next.js", "Zustand"]
        },
        "projects": [{"name": "E-commerce Platform", "description": "React Next.js storefront client."}],
        "certifications": []
    }

    # Candidate B (Weak Match)
    cand_weak = {
        "personal_info": {"name": "Mike Jones"},
        "education": [],
        "experience": [{"title": "SysAdmin", "company": "NetOps", "duration": "2023 - 2024"}],
        "skills": {"programming_languages": [], "frameworks": []},
        "projects": [],
        "certifications": []
    }

    res_strong = run_evaluation(cand_strong, job)
    res_weak = run_evaluation(cand_weak, job)
    
    assert res_strong["fit_score"] > res_weak["fit_score"]
    assert res_strong["fit_score"] >= 70.0
    assert res_weak["fit_score"] < 55.0

def test_fraud_overlap_detection():
    candidate_profile = {
        "experience": [
            {
                "title": "Software Engineer",
                "company": "Company A",
                "duration": "Jan 2020 - Dec 2022"
            },
            {
                "title": "Backend Lead",
                "company": "Company B",
                "duration": "Jun 2022 - Present"
            }
        ],
        "skills": {},
        "projects": []
    }
    
    analysis = analyze_fraud_and_stability(candidate_profile)
    assert analysis["has_flags"] is True
    assert len(analysis["timeline_overlaps"]) == 1
    assert "Company A" in analysis["timeline_overlaps"][0]["role_1"]
    assert "Company B" in analysis["timeline_overlaps"][0]["role_2"]
