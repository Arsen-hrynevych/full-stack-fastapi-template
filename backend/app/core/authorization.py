from enum import StrEnum


class UserRole(StrEnum):
    admin = "admin"
    manager = "manager"
    member = "member"


class Permission(StrEnum):
    users_read = "users_read"
    users_write = "users_write"
    metrics_read = "metrics_read"
    items_read_all = "items_read_all"


ROLE_PERMISSIONS: dict[UserRole, frozenset[Permission]] = {
    UserRole.admin: frozenset(Permission),
    UserRole.manager: frozenset(
        {
            Permission.users_read,
            Permission.metrics_read,
        }
    ),
    UserRole.member: frozenset(),
}


def role_has_permission(role: UserRole, permission: Permission) -> bool:
    return permission in ROLE_PERMISSIONS[role]


def permissions_for_role(role: UserRole) -> list[Permission]:
    return sorted(ROLE_PERMISSIONS[role], key=lambda permission: permission.value)
