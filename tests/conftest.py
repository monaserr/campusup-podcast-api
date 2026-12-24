import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.security import hash_password
from app.db.session import Base, get_db
from app.main import app
from app.models import Episode, Section, User, UserRole

engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture()
def db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    session = TestingSession()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture()
def client(db):
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture()
def section(db):
    s = Section(name="Campus Life", slug="campus-life", description="Campus stories")
    db.add(s)
    db.commit()
    db.refresh(s)
    return s


@pytest.fixture()
def other_section(db):
    s = Section(name="Study Skills", slug="study-skills", description="Study help")
    db.add(s)
    db.commit()
    db.refresh(s)
    return s


def make_episode(db, section, slug, title, duration=1200, plays=0, published=True):
    ep = Episode(
        title=title, slug=slug, description=f"Description of {title} for testing.",
        host="CampusUp Team", duration_seconds=duration, section_id=section.id,
        is_published=published, play_count=plays,
    )
    db.add(ep)
    db.commit()
    db.refresh(ep)
    return ep


@pytest.fixture()
def episodes(db, section, other_section):
    return [
        make_episode(db, section, "first-week", "Your First Week on Campus", 1320, 100),
        make_episode(db, section, "student-clubs", "How Student Clubs Work", 1680, 50),
        make_episode(db, other_section, "study-notes", "Study Notes That Help", 900, 200),
        make_episode(db, other_section, "draft-ep", "Unpublished Draft Episode", 600, 0, published=False),
    ]


_HASHED_PASSWORD = hash_password("Password123!")  # hash once, reuse in fixtures


def _make_user(db, email, role):
    user = User(email=email, full_name="Test User",
                hashed_password=_HASHED_PASSWORD, role=role)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def _auth_headers(client, email):
    resp = client.post("/api/v1/auth/login",
                       json={"email": email, "password": "Password123!"})
    assert resp.status_code == 200, resp.text
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}


@pytest.fixture()
def member(db, client):
    user = _make_user(db, "member@test.demo", UserRole.member)
    return user, _auth_headers(client, user.email)


@pytest.fixture()
def admin(db, client):
    user = _make_user(db, "admin@test.demo", UserRole.admin)
    return user, _auth_headers(client, user.email)


@pytest.fixture()
def member_headers(member):
    return member[1]


@pytest.fixture()
def admin_headers(admin):
    return admin[1]
