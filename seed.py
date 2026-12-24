"""Seed demo data: admin + member users, sections, and 12 podcast episodes.

Idempotent — safe to run more than once; existing rows (matched by email/slug)
are left untouched.

Usage:  python seed.py
Demo passwords below are for local demo use only.
"""

from datetime import datetime, timedelta, timezone

from sqlalchemy import select

from app.core.security import hash_password
from app.db.session import SessionLocal, init_db
from app.models.episode import Episode
from app.models.section import Section
from app.models.user import User, UserRole

DEMO_USERS = [
    ("admin@campusup.demo", "CampusUp Admin", "AdminDemo123!", UserRole.admin),
    ("member@campusup.demo", "Demo Member", "MemberDemo123!", UserRole.member),
]

SECTIONS = [
    ("Campus Life", "campus-life", "Everyday university life, clubs, and student community."),
    ("Study Skills", "study-skills", "Practical ways to study smarter and stay consistent."),
    ("Careers & Future", "careers-future", "Internships, CVs, and first steps after graduation."),
    ("Student Stories", "student-stories", "Real stories submitted by students, told on air."),
]

# title, slug, section slug, host, duration_seconds, description
EPISODES = [
    ("Welcome to CampusUp: Your First Week on Campus", "welcome-first-week", "campus-life", "Mohamed Nasser", 1320, "A friendly tour of what to expect in your first week: finding your lectures, meeting people, and settling into campus life."),
    ("How Student Clubs Actually Work", "how-student-clubs-work", "campus-life", "CampusUp Team", 1680, "What happens inside student clubs, how to join one without feeling lost, and why they matter beyond the CV line."),
    ("Balancing Lectures, Friends, and Rest", "balancing-lectures-friends-rest", "campus-life", "CampusUp Team", 1500, "Honest talk about time, energy, and saying no sometimes — without missing the best parts of university."),
    ("Study Smarter: Notes That Actually Help", "study-smarter-notes", "study-skills", "Mohamed Nasser", 1440, "Simple note-taking habits that make revision week far less painful, with examples from real lectures."),
    ("Beating Procrastination Before Exams", "beating-procrastination", "study-skills", "CampusUp Team", 1560, "Why we delay studying and small, realistic routines that get you started even on low-motivation days."),
    ("Group Projects Without the Drama", "group-projects-without-drama", "study-skills", "CampusUp Team", 1740, "Dividing work fairly, communicating early, and presenting as a team — lessons from projects that went right and wrong."),
    ("Your First Internship: Where to Start", "first-internship-where-to-start", "careers-future", "Mohamed Nasser", 1920, "How to find internships as a student, what companies actually look for, and how to apply with confidence."),
    ("Building a CV While You Are Still Studying", "building-a-cv-while-studying", "careers-future", "CampusUp Team", 1620, "Turning coursework, projects, and club work into a CV that reads honestly and stands out."),
    ("From Classroom Projects to Portfolio", "classroom-projects-to-portfolio", "careers-future", "Mohamed Nasser", 1800, "Why your university projects deserve a portfolio, and how to present them so employers understand your work."),
    ("The Commute That Changed My Routine", "the-commute-that-changed-my-routine", "student-stories", "CampusUp Team", 1260, "A student story about a long daily commute that became reading time, podcast time, and a quiet start to the day."),
    ("Failing a Subject and Coming Back Stronger", "failing-and-coming-back", "student-stories", "CampusUp Team", 1980, "An honest story about failing, asking for help, and rebuilding study habits the following semester."),
    ("Finding My People in Second Year", "finding-my-people-second-year", "student-stories", "CampusUp Team", 1380, "Making friends after first year is possible — one student's story of joining late and belonging anyway."),
]


def seed() -> None:
    init_db()
    db = SessionLocal()
    try:
        for email, name, password, role in DEMO_USERS:
            if not db.scalar(select(User).where(User.email == email)):
                db.add(User(email=email, full_name=name,
                            hashed_password=hash_password(password), role=role))
        db.commit()

        section_by_slug: dict[str, Section] = {}
        for name, slug, description in SECTIONS:
            section = db.scalar(select(Section).where(Section.slug == slug))
            if not section:
                section = Section(name=name, slug=slug, description=description)
                db.add(section)
                db.commit()
                db.refresh(section)
            section_by_slug[slug] = section

        now = datetime.now(timezone.utc)
        created = 0
        for i, (title, slug, section_slug, host, duration, description) in enumerate(EPISODES):
            if db.scalar(select(Episode).where(Episode.slug == slug)):
                continue
            db.add(Episode(
                title=title, slug=slug, description=description, host=host,
                duration_seconds=duration, section_id=section_by_slug[section_slug].id,
                is_published=True, play_count=(len(EPISODES) - i) * 37,
                published_at=now - timedelta(days=(len(EPISODES) - i) * 3),
            ))
            created += 1
        db.commit()
        print(f"Seed complete: {len(DEMO_USERS)} demo users, "
              f"{len(SECTIONS)} sections, {created} new episodes "
              f"({len(EPISODES)} total in catalogue).")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
