"""Seed foundational role codes for development.

Does not create users or passwords.
"""

from sqlalchemy.orm import Session

from app.database.models import Role

ROLE_SEEDS = [
    ("EMPLOYEE", "Standard company portal user"),
    ("SECURITY_ANALYST", "SOC analyst"),
    ("ADMIN", "System administrator"),
    ("AUDITOR", "Read-only auditor"),
]


def seed_roles(db: Session) -> int:
    created = 0
    for code, description in ROLE_SEEDS:
        existing = db.query(Role).filter(Role.code == code).one_or_none()
        if existing is None:
            db.add(Role(code=code, description=description))
            created += 1
    if created:
        db.commit()
    return created
