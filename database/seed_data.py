import requests
import time
import os

BASE_URL = "http://localhost:8000/api/v1"

# Define mock resume profiles
RESUMES = {
    "john_doe": {
        "name": "John Doe",
        "email": "john.doe@perfectmatch.com",
        "role": "candidate",
        "content": """
John Doe
San Francisco, CA | john.doe@perfectmatch.com | (555) 019-2834 | github.com/johndoe
SENIOR FRONTEND ENGINEER

SUMMARY
Passionate Senior Frontend Engineer with 6 years of experience architecting high-performance web applications using React, Next.js, and TypeScript. Expert in state management, rendering optimizations, and building responsive enterprise dashboards.

TECHNICAL SKILLS
Programming Languages: JavaScript, TypeScript, HTML, CSS, SQL, Python
Frameworks: React, Next.js, Redux, Zustand, Tailwind, Node.js, FastAPI
Databases: PostgreSQL, Redis, MongoDB
Tools & Cloud: Git, GitHub, Docker, AWS, GitHub Actions, Vercel

PROFESSIONAL EXPERIENCE
Senior Frontend Engineer | Google | Jan 2022 - Present
- Spearheaded the engineering of a responsive React-based client web application, increasing mobile user conversion rate by 28%.
- Refactored legacy state management, migrating to Zustand and resolving critical re-render bottlenecks.
- Mentored 4 junior developers and established frontend testing guidelines using Jest and React Testing Library.

Frontend Developer | Stripe | Jun 2019 - Dec 2021
- Architected high-throughput dashboard pages using Next.js and Tailwind CSS, reducing average page load times by 35%.
- Integrated complex payment gateway APIs and managed global state distributions across micro-frontends.

EDUCATION
Master of Science in Computer Science | Stanford University | 2019
Bachelor of Science in Computer Science | UC Berkeley | 2017

CERTIFICATIONS
AWS Certified Solutions Architect | Amazon | 2023
        """
    },
    "jane_smith": {
        "name": "Jane Smith",
        "email": "jane.smith@partialmatch.com",
        "role": "candidate",
        "content": """
Jane Smith
Austin, TX | jane.smith@partialmatch.com | (555) 024-9812 | linkedin.com/in/janesmith
SOFTWARE ENGINEER

SUMMARY
Versatile Software Engineer with 3 years of experience specializing in backend API development with Python and FastAPI, with auxiliary exposure to React frontend layouts.

TECHNICAL SKILLS
Programming Languages: Python, SQL, JavaScript, HTML, CSS
Frameworks: FastAPI, Django, Flask, React, Pandas
Databases: PostgreSQL, MySQL, Redis
Tools: Git, GitHub, Docker, Postman, Linux

PROFESSIONAL EXPERIENCE
Backend Developer | TechCorp Inc. | Mar 2021 - Present
- Developed scalable RESTful APIs using FastAPI and PostgreSQL, reducing average database query latency by 20%.
- Created automated python ETL scripts to ingest and process large datasets, increasing data pipeline reliability.
- Handled minor frontend integrations, building React tables and simple forms.

Junior Developer | WebLabs | Jan 2020 - Feb 2021
- Worked on website development, fixing CSS layouts and adding JavaScript features to client homepages.

EDUCATION
Bachelor of Science in Information Technology | UT Austin | 2019
        """
    },
    "mike_jones": {
        "name": "Mike Jones",
        "email": "mike.jones@weakmatch.com",
        "role": "candidate",
        "content": """
Mike Jones
Seattle, WA | mike.jones@weakmatch.com | (555) 088-3419
SYSTEMS ADMINISTRATOR

SUMMARY
Dedicated Systems Administrator with 4 years of experience managing Linux infrastructure, cloud server deployments, and containerized dev environments.

TECHNICAL SKILLS
Operating Systems: Linux, Ubuntu, CentOS, Windows Server
Tools: Docker, Docker-Compose, Kubernetes, Ansible, Git, Bash
Cloud: AWS, CloudWatch, EC2, S3
Databases: MySQL, SQLite

PROFESSIONAL EXPERIENCE
Systems Administrator | NetOps Solutions | Jan 2020 - Present
- Managed containerized server clusters using Docker and Kubernetes, ensuring 99.9% application uptime.
- Scripted automated backup and recovery operations in Bash, reducing data recovery times by 50%.
- Maintained network security configurations and patched server vulnerabilities.

IT Support Technician | HelpDesk Corp | Aug 2018 - Dec 2019
- Provided technical support for hardware diagnostics and active directory configurations.

EDUCATION
Associate Degree in Network Administration | Seattle College | 2018
        """
    }
}

def seed():
    print("=== TalentLens AI Seeding Script ===")
    print("Checking backend API status...")
    try:
        res = requests.get("http://localhost:8000/")
        if res.status_code != 200:
            print("Backend returned non-200. Please start the FastAPI backend first.")
            return
    except Exception:
        print("Backend API not reachable. Please start the FastAPI backend on port 8000 first.")
        print("Command: cd backend/app && uvicorn main:app --reload")
        return

    # 1. Register Recruiter
    print("\n[1] Creating Recruiter account...")
    recruiter_email = "recruiter@talentlens.ai"
    recruiter_pw = "password123"
    
    # Attempt login first
    login_res = requests.post(f"{BASE_URL}/auth/login", json={
        "email": recruiter_email,
        "password": recruiter_pw
      })
      
    if login_res.status_code == 200:
        print("Recruiter already exists. Logged in.")
        token = login_res.json()["access_token"]
    else:
        # Register
        reg_res = requests.post(f"{BASE_URL}/auth/register", json={
            "name": "Sarah Jenkins",
            "email": recruiter_email,
            "password": recruiter_pw,
            "role": "recruiter"
        })
        if reg_res.status_code == 200:
            print("Recruiter registered successfully.")
            # Login
            login_res = requests.post(f"{BASE_URL}/auth/login", json={
                "email": recruiter_email,
                "password": recruiter_pw
            })
            token = login_res.json()["access_token"]
        else:
            print(f"Failed to register recruiter: {reg_res.text}")
            return

    # 2. Post Job Opening
    print("\n[2] Creating 'Senior Frontend Engineer' Job Posting...")
    job_payload = {
        "title": "Senior Frontend Engineer",
        "description": "We are seeking a Senior Frontend Engineer to lead the architecture of our next-generation web application. You will be responsible for defining state management patterns, optimizing client-side rendering speeds, and implementing responsive, accessible UIs using React, Next.js, TypeScript, and Tailwind CSS. The ideal candidate has deep expertise in web performance profiling and state utilities like Zustand or Redux.",
        "required_skills": ["React", "Next.js", "TypeScript", "Tailwind", "JavaScript"],
        "preferred_skills": ["Zustand", "Docker", "AWS", "Jest"],
        "experience_min": 5,
        "experience_max": 10,
        "education_required": "BS"
    }
    
    job_res = requests.post(
        f"{BASE_URL}/jobs",
        headers={"Authorization": f"Bearer {token}"},
        json=job_payload
    )
    
    if job_res.status_code != 200:
        print(f"Failed to create job: {job_res.text}")
        return
        
    job_id = job_res.json()["id"]
    print(f"Job created successfully! Job ID: {job_id}")

    # 3. Create Candidates and Upload Resumes
    print("\n[3] Seeding candidates and uploading resumes...")
    
    os.makedirs("./temp_resumes", exist_ok=True)
    
    for key, cand in RESUMES.items():
        print(f"\nProcessing candidate: {cand['name']}...")
        # Create resume file
        file_path = f"./temp_resumes/{key}.txt"
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(cand["content"])
            
        # Register Candidate User
        cand_reg_res = requests.post(f"{BASE_URL}/auth/register", json={
            "name": cand["name"],
            "email": cand["email"],
            "password": "password123",
            "role": "candidate"
        })
        
        if cand_reg_res.status_code != 200 and "already exists" not in cand_reg_res.text:
            print(f"Failed to register candidate {cand['name']}: {cand_reg_res.text}")
            continue
            
        # Login Candidate to get candidate token
        cand_login_res = requests.post(f"{BASE_URL}/auth/login", json={
            "email": cand["email"],
            "password": "password123"
        })
        
        if cand_login_res.status_code != 200:
            print(f"Failed to login candidate: {cand_login_res.text}")
            continue
            
        cand_token = cand_login_res.json()["access_token"]
        
        # Upload resume to API
        with open(file_path, "rb") as f:
            upload_res = requests.post(
                f"{BASE_URL}/resume/upload?job_id={job_id}",
                headers={"Authorization": f"Bearer {cand_token}"},
                files={"file": (f"{key}.txt", f, "text/plain")}
            )
            
        if upload_res.status_code == 200:
            print(f"Resume uploaded for {cand['name']}. Semantic matching pipeline triggered in background.")
        else:
            print(f"Failed to upload resume: {upload_res.text}")

    # 4. Wait for background processing and print results
    print("\n[4] Waiting for background NLP pipeline to complete...")
    time.sleep(3) # Give background tasks 3 seconds to complete
    
    leaderboard_res = requests.get(
        f"{BASE_URL}/analysis/job/{job_id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    if leaderboard_res.status_code == 200:
        print("\n=== SEMANTIC LEADERBOARD RESULT ===")
        print("Rank | Candidate Name | Job Fit Score | ATS Score | Recommendation")
        print("-" * 75)
        for idx, eval_data in enumerate(leaderboard_res.json()):
            print(f"#{idx+1:2} | {eval_data['candidate']['name']:14} | {eval_data['fit_score']:12}% | {eval_data['ats_score']:8}% | {eval_data['explanation']['recommendation']}")
        print("-" * 75)
    else:
        print("Failed to retrieve leaderboard.")

    # Clean up temp files
    try:
        for key in RESUMES.keys():
            os.remove(f"./temp_resumes/{key}.txt")
        os.rmdir("./temp_resumes")
    except Exception:
        pass

if __name__ == "__main__":
    seed()
