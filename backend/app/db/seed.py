"""Idempotent seed script for roles, permissions, and the initial admin user.

Run with:  python -m app.db.seed

Safe to re-run: existing roles/permissions/admin are left untouched (no
duplicates created, no passwords overwritten).
"""
import sys

from app.core.config import get_settings
from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models.user import Permission, Role, RolePermission, User
from app.utils.normalization import normalize_email

# Resource.action permissions for the MVP surface area. Extending later
# (project-level, department-level, field-level, AI-agent scoping) does not
# require changing this shape - just adding rows.
DEFAULT_PERMISSIONS: list[tuple[str, str]] = [
    ("leads", "read"),
    ("leads", "create"),
    ("leads", "update"),
    ("leads", "archive"),
    ("parties", "read"),
    ("parties", "create"),
    ("parties", "update"),
    ("parties", "archive"),
    ("organizations", "read"),
    ("organizations", "create"),
    ("organizations", "update"),
    ("properties", "read"),
    ("properties", "create"),
    ("properties", "update"),
    ("properties", "archive"),
    ("projects", "read"),
    ("projects", "create"),
    ("projects", "update"),
    ("projects", "archive"),
    ("meetings", "read"),
    ("meetings", "create"),
    ("meetings", "update"),
    ("meetings", "archive"),
    ("payments", "read"),
    ("payments", "create"),
    ("payments", "update"),
    ("payments", "archive"),
    ("tasks", "read"),
    ("tasks", "create"),
    ("tasks", "update"),
    ("timeline", "read"),
    ("users", "manage"),
    ("roles", "manage"),
]

# role_name -> list of (resource, action); "*" means every permission above.
DEFAULT_ROLES: dict[str, list[tuple[str, str]] | str] = {
    "admin": "*",
    "office_manager": [
        ("leads", "read"), ("leads", "create"), ("leads", "update"), ("leads", "archive"),
        ("parties", "read"), ("parties", "create"), ("parties", "update"), ("parties", "archive"),
        ("organizations", "read"), ("organizations", "create"), ("organizations", "update"),
        ("properties", "read"), ("properties", "create"), ("properties", "update"), ("properties", "archive"),
        ("projects", "read"), ("projects", "create"), ("projects", "update"), ("projects", "archive"),
        ("meetings", "read"), ("meetings", "create"), ("meetings", "update"), ("meetings", "archive"),
        ("payments", "read"), ("payments", "create"), ("payments", "update"), ("payments", "archive"),
        ("tasks", "read"), ("tasks", "create"), ("tasks", "update"),
        ("timeline", "read"),
    ],
    "sales": [
        ("leads", "read"), ("leads", "create"), ("leads", "update"),
        ("parties", "read"), ("parties", "create"), ("parties", "update"),
        ("organizations", "read"),
        ("projects", "read"), ("projects", "create"),
        ("meetings", "read"), ("meetings", "create"), ("meetings", "update"),
        ("tasks", "read"), ("tasks", "create"), ("tasks", "update"),
        ("timeline", "read"),
    ],
    "read_only": [
        ("leads", "read"), ("parties", "read"), ("organizations", "read"),
        ("properties", "read"), ("projects", "read"), ("meetings", "read"), ("payments", "read"),
        ("tasks", "read"), ("timeline", "read"),
    ],
}


def seed_permissions(db) -> dict[tuple[str, str], Permission]:
    existing = {(p.resource, p.action): p for p in db.query(Permission).all()}
    for resource, action in DEFAULT_PERMISSIONS:
        if (resource, action) not in existing:
            perm = Permission(resource=resource, action=action)
            db.add(perm)
            db.flush()
            existing[(resource, action)] = perm
            print(f"  + permission {resource}.{action}")
    return existing


def seed_roles(db, permissions: dict[tuple[str, str], Permission]) -> dict[str, Role]:
    existing_roles = {r.name: r for r in db.query(Role).all()}
    for role_name, perm_spec in DEFAULT_ROLES.items():
        role = existing_roles.get(role_name)
        if role is None:
            role = Role(name=role_name, description=f"Seeded role: {role_name}")
            db.add(role)
            db.flush()
            existing_roles[role_name] = role
            print(f"  + role {role_name}")

        wanted_perms = (
            list(permissions.values()) if perm_spec == "*" else [permissions[k] for k in perm_spec]
        )
        existing_perm_ids = {
            rp.permission_id
            for rp in db.query(RolePermission).filter(RolePermission.role_id == role.id).all()
        }
        for perm in wanted_perms:
            if perm.id not in existing_perm_ids:
                db.add(RolePermission(role_id=role.id, permission_id=perm.id))
        db.flush()
    return existing_roles


def seed_admin_user(db, roles: dict[str, Role]) -> None:
    settings = get_settings()
    if not settings.initial_admin_email or not settings.initial_admin_password:
        print("  ! INITIAL_ADMIN_EMAIL / INITIAL_ADMIN_PASSWORD not set - skipping admin seed")
        return

    email_normalized = normalize_email(settings.initial_admin_email)
    existing = db.query(User).filter(User.email_normalized == email_normalized).one_or_none()
    if existing is not None:
        print(f"  = admin user {email_normalized} already exists - not modified")
        return

    admin_role = roles.get("admin")
    user = User(
        name=settings.initial_admin_name,
        email_raw=settings.initial_admin_email,
        email_normalized=email_normalized,
        password_hash=hash_password(settings.initial_admin_password),
        is_active=True,
        role_id=admin_role.id if admin_role else None,
    )
    db.add(user)
    db.flush()
    print(f"  + admin user {email_normalized}")


def main() -> int:
    db = SessionLocal()
    try:
        print("Seeding permissions...")
        permissions = seed_permissions(db)
        print("Seeding roles...")
        roles = seed_roles(db, permissions)
        print("Seeding initial admin user...")
        seed_admin_user(db, roles)
        db.commit()
        print("Seed complete.")
        return 0
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    sys.exit(main())
