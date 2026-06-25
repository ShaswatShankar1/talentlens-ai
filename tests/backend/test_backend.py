import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import sys
import os

# Ensure backend app is in Python path for testing
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../backend")))
from app.main import app
from app.core.database import Base, get_db

# Create an in-memory SQLite database for testing, avoiding Postgres side effects
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Override the database dependency in FastAPI
def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

# Initialize database tables
Base.metadata.create_all(bind=engine)

client = TestClient(app)

@pytest.fixture(autouse=True)
def clean_db():
    # Clear tables before each test
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield

def test_api_root_healthy():
    response = client.get("/")
    assert response.status_code == 200
    assert "healthy" in response.json()["status"]

def test_user_registration_and_login():
    # Register candidate
    reg_response = client.post("/api/v1/auth/register", json={
        "name": "Alex Johnson",
        "email": "alex@candidate.com",
        "password": "password123",
        "role": "candidate"
    })
    assert reg_response.status_code == 200
    assert reg_response.json()["email"] == "alex@candidate.com"
    assert reg_response.json()["role"] == "candidate"

    # Login
    login_response = client.post("/api/v1/auth/login", json={
        "email": "alex@candidate.com",
        "password": "password123"
    })
    assert login_response.status_code == 200
    assert "access_token" in login_response.json()
    assert login_response.json()["role"] == "candidate"

def test_rbac_job_creation_permissions():
    # Register candidate and recruiter
    client.post("/api/v1/auth/register", json={
        "name": "Candidate User",
        "email": "candidate@test.com",
        "password": "password123",
        "role": "candidate"
    })
    client.post("/api/v1/auth/register", json={
        "name": "Recruiter User",
        "email": "recruiter@test.com",
        "password": "password123",
        "role": "recruiter"
    })

    # Get tokens
    cand_token = client.post("/api/v1/auth/login", json={
        "email": "candidate@test.com",
        "password": "password123"
    }).json()["access_token"]
    
    rec_token = client.post("/api/v1/auth/login", json={
        "email": "recruiter@test.com",
        "password": "password123"
    }).json()["access_token"]

    job_payload = {
        "title": "Backend Engineer",
        "description": "FastAPI specialist needed for building high-throughput APIs.",
        "required_skills": ["FastAPI", "Python"],
        "preferred_skills": ["PostgreSQL"],
        "experience_min": 3,
        "experience_max": 6,
        "education_required": "BS"
    }

    # 1. Candidate tries to create job (Should be Forbidden 403)
    forbidden_res = client.post(
        "/api/v1/jobs",
        headers={"Authorization": f"Bearer {cand_token}"},
        json=job_payload
    )
    assert forbidden_res.status_code == 403

    # 2. Recruiter creates job (Should succeed 200)
    success_res = client.post(
        "/api/v1/jobs",
        headers={"Authorization": f"Bearer {rec_token}"},
        json=job_payload
    )
    assert success_res.status_code == 200
    assert success_res.json()["title"] == "Backend Engineer"

    # 3. Retrieve jobs publicly
    list_res = client.get("/api/v1/jobs")
    assert list_res.status_code == 200
    assert len(list_res.json()) == 1
    assert list_res.json()[0]["title"] == "Backend Engineer"
