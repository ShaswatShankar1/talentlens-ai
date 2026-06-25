import re
from typing import Dict, Any, List

# Standard Skill Taxonomy for categorization
SKILLS_TAXONOMY = {
    "programming_languages": [
        "python", "javascript", "typescript", "java", "c\\+\\+", "c#", "ruby", "go", "golang",
        "rust", "php", "swift", "kotlin", "scala", "r", "matlab", "html", "css", "sql"
    ],
    "frameworks": [
        "react", "next\\.js", "angular", "vue", "django", "fastapi", "flask", "spring boot",
        "express", "node\\.js", "laravel", "rails", "svelte", "jquery", "pytorch", "tensorflow",
        "keras", "scikit-learn", "pandas", "numpy"
    ],
    "databases": [
        "postgresql", "postgres", "mongodb", "redis", "mysql", "sqlite", "mariadb", "oracle",
        "cassandra", "dynamodb", "elasticsearch", "neo4j", "firebase"
    ],
    "cloud_technologies": [
        "aws", "amazon web services", "gcp", "google cloud", "azure", "docker", "kubernetes",
        "terraform", "ansible", "jenkins", "circleci", "github actions", "heroku", "netlify",
        "vercel"
    ],
    "tools": [
        "git", "github", "gitlab", "jira", "confluence", "figma", "postman", "webpack", "vite",
        "npm", "yarn", "pip", "docker-compose", "linux", "bash", "vscode"
    ]
}

def extract_personal_info(text: str) -> Dict[str, Any]:
    """
    Extracts name, email, phone, location, and social links (LinkedIn, GitHub, Portfolio).
    """
    info = {
        "name": "Unknown Candidate",
        "email": None,
        "phone": None,
        "location": None,
        "linkedin": None,
        "github": None,
        "portfolio": None
    }
    
    # Email extraction
    email_match = re.search(r"[\w\.-]+@[\w\.-]+\.\w+", text)
    if email_match:
        info["email"] = email_match.group(0)
        
    # Phone extraction (various formats)
    phone_match = re.search(
        r"((?:\+\d{1,3}[\s-]?)?\(?\d{3}\)?[\s-]?\d{3}[\s-]?\d{4})", text
    )
    if phone_match:
        info["phone"] = phone_match.group(0)
        
    # Social links
    linkedin_match = re.search(r"(https?://(?:www\.)?linkedin\.com/in/[\w\.-]+)", text, re.IGNORECASE)
    if linkedin_match:
        info["linkedin"] = linkedin_match.group(0)
        
    github_match = re.search(r"(https?://(?:www\.)?github\.com/[\w\.-]+)", text, re.IGNORECASE)
    if github_match:
        info["github"] = github_match.group(0)
        
    portfolio_match = re.search(
        r"(https?://(?:www\.)?(?!linkedin|github)[\w\.-]+\.(?:com|org|net|io|me|dev)(?:/[\w\.-]*)*)",
        text, re.IGNORECASE
    )
    if portfolio_match:
        info["portfolio"] = portfolio_match.group(0)

    # Name heuristic: Look at the first few lines of the resume
    lines = [line.strip() for line in text.split("\n") if line.strip()]
    if lines:
        # Check first 3 lines
        for line in lines[:3]:
            # A name shouldn't contain email, urls, phone, or common resume labels
            if (not "@" in line and 
                not "http" in line and 
                not "resume" in line.lower() and 
                not "cv" in line.lower() and
                not "page" in line.lower() and
                re.match(r"^[A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,3}$", line)):
                info["name"] = line
                break
        
        # Fallback if name not found via strict regex: use first line if reasonable length
        if info["name"] == "Unknown Candidate" and len(lines[0]) < 40 and not "@" in lines[0] and not "http" in lines[0]:
            info["name"] = lines[0]
            
    # Simple location extraction (City, State/Country)
    location_match = re.search(r"\b([A-Z][a-zA-Z\s]+,\s*[A-Z]{2}\b|[A-Z][a-zA-Z\s]+,\s*[A-Z][a-zA-Z\s]+)\b", text)
    if location_match:
        # Exclude matches containing months, universities, or companies
        loc = location_match.group(0)
        exclusions = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december", "university", "inc", "ltd", "corp"]
        if not any(ex in loc.lower() for ex in exclusions):
            info["location"] = loc

    return info

def split_sections(text: str) -> Dict[str, str]:
    """
    Splits the resume text into distinct sections based on common headings.
    """
    headings = {
        "summary": [r"summary", r"profile", r"about me", r"objective"],
        "experience": [r"experience", r"employment", r"work history", r"professional experience", r"history"],
        "education": [r"education", r"academic", r"studies"],
        "skills": [r"skills", r"technical skills", r"technologies", r"core competencies"],
        "projects": [r"projects", r"personal projects", r"key projects", r"academic projects"],
        "certifications": [r"certifications", r"licenses", r"certs", r"credentials"]
    }
    
    sections = {}
    lines = text.split("\n")
    current_section = "summary"
    sections[current_section] = []
    
    for line in lines:
        cleaned_line = line.strip()
        if not cleaned_line:
            continue
            
        # Check if the line matches a section heading
        is_heading = False
        for sec_name, patterns in headings.items():
            for pattern in patterns:
                # Matches heading if it's the entire line or preceded/followed by dashes, and small length
                if re.match(r"^[^a-zA-Z]*" + pattern + r"[^a-zA-Z]*$", cleaned_line, re.IGNORECASE) and len(cleaned_line) < 30:
                    current_section = sec_name
                    if current_section not in sections:
                        sections[current_section] = []
                    is_heading = True
                    break
            if is_heading:
                break
                
        if not is_heading:
            sections[current_section].append(line)
            
    return {k: "\n".join(v) for k, v in sections.items() if v}

def extract_skills(text: str) -> Dict[str, List[str]]:
    """
    Extracts and categorizes skills from the text based on our taxonomy.
    """
    extracted = {k: [] for k in SKILLS_TAXONOMY.keys()}
    text_lower = text.lower()
    
    for category, skills in SKILLS_TAXONOMY.items():
        for skill in skills:
            # Match word boundaries. Special handling for C++ and .NET or Next.js
            pattern = r"\b" + skill + r"\b"
            if "++" in skill:
                pattern = r"\bc\+\+\b"
            elif "\\." in skill:
                pattern = r"\b" + skill.replace("\\.", "\\.") + r"\b"
            
            if re.search(pattern, text_lower):
                # Format skill nicely (e.g. capitalize python -> Python, next\.js -> Next.js)
                display_name = skill.replace("\\", "").title()
                if display_name.lower() == "javascript":
                    display_name = "JavaScript"
                elif display_name.lower() == "typescript":
                    display_name = "TypeScript"
                elif display_name.lower() == "next.js":
                    display_name = "Next.js"
                elif display_name.lower() == "fastapi":
                    display_name = "FastAPI"
                elif display_name.lower() == "node.js":
                    display_name = "Node.js"
                elif display_name.lower() == "mongodb":
                    display_name = "MongoDB"
                elif display_name.lower() == "postgresql":
                    display_name = "PostgreSQL"
                elif display_name.lower() == "github":
                    display_name = "GitHub"
                elif display_name.lower() == "gitlab":
                    display_name = "GitLab"
                elif display_name.lower() == "sql":
                    display_name = "SQL"
                elif display_name.lower() == "html":
                    display_name = "HTML"
                elif display_name.lower() == "css":
                    display_name = "CSS"
                elif display_name.lower() == "aws":
                    display_name = "AWS"
                elif display_name.lower() == "gcp":
                    display_name = "GCP"
                
                extracted[category].append(display_name)
                
    return extracted

def extract_education(edu_text: str) -> List[Dict[str, Any]]:
    """
    Extracts degrees, universities, GPAs, and graduation years from the education section.
    """
    if not edu_text:
        return []
        
    records = []
    # Split by lines or paragraphs
    blocks = [b.strip() for b in edu_text.split("\n") if b.strip()]
    
    # Common degree patterns
    degree_patterns = [
        r"(b\.?\s*s\.?\s*c\.?\s*s\.?|b\.?\s*tech|b\.?\s*e\.?|bachelor(?:'s)?\s+of\s+[a-zA-Z\s\(\)]+)",
        r"(m\.?\s*s\.?\s*c\.?\s*s\.?|m\.?\s*tech|m\.?\s*e\.?|master(?:'s)?\s+of\s+[a-zA-Z\s\(\)]+|mba)",
        r"(ph\.?d\.?|doctor\s+of\s+philosophy)"
    ]
    
    for block in blocks:
        record = {
            "degree": "Degree Unknown",
            "university": "University Unknown",
            "graduation_year": None,
            "gpa": None
        }
        
        # Find Degree
        degree_found = False
        for pattern in degree_patterns:
            match = re.search(pattern, block, re.IGNORECASE)
            if match:
                record["degree"] = match.group(1).strip().title()
                degree_found = True
                break
                
        # Skip block if it doesn't look like an education entry (no degree, no university keyword)
        if not degree_found and not any(k in block.lower() for k in ["university", "college", "institute", "school"]):
            continue
            
        # Find University
        uni_match = re.search(r"([A-Za-z0-9\s'\.-]+(?:University|College|Institute|School|Academy)[A-Za-z0-9\s'\.-]*)", block, re.IGNORECASE)
        if uni_match:
            record["university"] = uni_match.group(1).strip()
            
        # Find Year
        year_match = re.search(r"\b(19\d{2}|20\d{2})\b", block)
        if year_match:
            record["graduation_year"] = int(year_match.group(1))
            
        # Find GPA
        gpa_match = re.search(r"\b(gpa\b[^0-9]*\b[0-4]\.\d{1,2}(?:\s*/\s*4\.0)?|[0-4]\.\d{1,2}\s*gpa)\b", block, re.IGNORECASE)
        if gpa_match:
            # Extract just the float
            gpa_float_match = re.search(r"\b([0-4]\.\d{1,2})\b", gpa_match.group(0))
            if gpa_float_match:
                record["gpa"] = float(gpa_float_match.group(1))
                
        records.append(record)
        
    return records

def extract_experience(exp_text: str) -> List[Dict[str, Any]]:
    """
    Extracts professional roles, companies, duration, and responsibilities.
    """
    if not exp_text:
        return []
        
    roles = []
    # Split by blocks that look like new jobs: usually starts with a date range
    # e.g., Jan 2020 - Present, 2018 - 2020, June 2017 to Dec 2019
    date_range_pattern = r"\b((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*[\s-]*\d{4}|\d{4})[\s-]*(?:to|-|until)[\s-]*(Present|(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*[\s-]*\d{4}|\d{4})\b"
    
    lines = exp_text.split("\n")
    current_role = None
    
    for line in lines:
        cleaned_line = line.strip()
        if not cleaned_line:
            continue
            
        # Check if this line starts a new job entry
        date_match = re.search(date_range_pattern, cleaned_line, re.IGNORECASE)
        
        # If we see a date range, or a common job title pattern, and it's a short line
        is_job_title = any(t in cleaned_line.lower() for t in ["engineer", "developer", "architect", "manager", "lead", "analyst", "consultant", "intern", "specialist"])
        
        if date_match or (is_job_title and len(cleaned_line) < 80):
            if current_role:
                roles.append(current_role)
                
            current_role = {
                "title": "Software Engineer",  # Fallback
                "company": "Company Inc.",     # Fallback
                "duration": cleaned_line,      # Raw date line
                "responsibilities": []
            }
            
            # Extract dates
            if date_match:
                current_role["duration"] = date_match.group(0)
                
            # Attempt to parse title and company
            # E.g. "Senior Software Engineer - Google" or "Google | Frontend Lead"
            parts = re.split(r"[\-\|·@,]\s*", cleaned_line)
            if len(parts) >= 2:
                # Find which one is the title and which is company
                p1, p2 = parts[0].strip(), parts[1].strip()
                if any(t in p1.lower() for t in ["engineer", "developer", "architect", "manager", "lead", "analyst"]):
                    current_role["title"] = p1
                    current_role["company"] = p2
                else:
                    current_role["title"] = p2
                    current_role["company"] = p1
            else:
                current_role["title"] = cleaned_line
                
        elif current_role:
            # It's a bullet point or description line for the current role
            if cleaned_line.startswith(("-", "*", "•")):
                cleaned_line = cleaned_line.lstrip("-*• ").strip()
            current_role["responsibilities"].append(cleaned_line)
            
    if current_role:
        roles.append(current_role)
        
    return roles

def extract_projects(proj_text: str) -> List[Dict[str, Any]]:
    """
    Extracts personal/professional projects, technologies used, and descriptions.
    """
    if not proj_text:
        return []
        
    projects = []
    lines = proj_text.split("\n")
    current_proj = None
    
    for line in lines:
        cleaned = line.strip()
        if not cleaned:
            continue
            
        # New project heuristic: short line, starts with capitalized words or letters,
        # or has a github link / date.
        is_new_project = (len(cleaned) < 60 and 
                         re.match(r"^[A-Z][A-Za-z0-9\s'\.\-\+]+$", cleaned) and 
                         not any(k in cleaned.lower() for k in ["github", "link", "http"]))
        
        if is_new_project or (current_proj is None and len(cleaned) < 80):
            if current_proj:
                projects.append(current_proj)
            current_proj = {
                "name": cleaned,
                "description": "",
                "technologies": []
            }
            # Look for technologies in parentheses, e.g. "TalentLens (React, Node.js)"
            tech_match = re.search(r"\(([^)]+)\)", cleaned)
            if tech_match:
                current_proj["technologies"] = [t.strip() for t in tech_match.group(1).split(",")]
                current_proj["name"] = cleaned.split("(")[0].strip()
        elif current_proj:
            # Bullet point or description
            bullet = cleaned.lstrip("-*• ").strip()
            if current_proj["description"]:
                current_proj["description"] += " " + bullet
            else:
                current_proj["description"] = bullet
                
            # Scan description line for skills
            for cat, skills in SKILLS_TAXONOMY.items():
                for skill in skills:
                    if re.search(r"\b" + skill + r"\b", bullet.lower()):
                        display_name = skill.replace("\\", "").title()
                        if display_name not in current_proj["technologies"]:
                            current_proj["technologies"].append(display_name)
                            
    if current_proj:
        projects.append(current_proj)
        
    return projects

def extract_certifications(cert_text: str) -> List[Dict[str, Any]]:
    """
    Extracts certifications, organizations, and validity.
    """
    if not cert_text:
        return []
        
    certs = []
    lines = [l.strip() for l in cert_text.split("\n") if l.strip()]
    
    providers = ["AWS", "Amazon", "Google", "Microsoft", "Azure", "Cisco", "CompTIA", "Oracle", "Scrum Alliance", "Salesforce", "PMI", "PMP"]
    
    for line in lines:
        cert = {
            "name": line,
            "provider": "Unknown Provider",
            "year": None
        }
        
        # Clean bullet marks
        line_clean = line.lstrip("-*• ").strip()
        cert["name"] = line_clean
        
        # Look for provider
        for provider in providers:
            if provider.lower() in line_clean.lower():
                cert["provider"] = provider
                break
                
        # Look for year
        year_match = re.search(r"\b(19\d{2}|20\d{2})\b", line_clean)
        if year_match:
            cert["year"] = int(year_match.group(1))
            
        certs.append(cert)
        
    return certs

def extract_all(text: str) -> Dict[str, Any]:
    """
    Processes the entire cleaned text and returns a highly structured resume JSON.
    """
    personal_info = extract_personal_info(text)
    sections = split_sections(text)
    
    # Extract specific sections with clean fallback to global text
    skills = extract_skills(sections.get("skills", text))
    education = extract_education(sections.get("education", text))
    experience = extract_experience(sections.get("experience", text))
    projects = extract_projects(sections.get("projects", text))
    certifications = extract_certifications(sections.get("certifications", text))
    
    # Compile the full report
    return {
        "personal_info": personal_info,
        "education": education,
        "experience": experience,
        "skills": skills,
        "projects": projects,
        "certifications": certifications
    }

if __name__ == "__main__":
    print("Extractor module loaded successfully.")
