from dataclasses import dataclass


@dataclass(frozen=True)
class Role:
    name: str
    permissions: frozenset[str] = frozenset()

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValueError("Role name cannot be empty.")


@dataclass(frozen=True)
class RoleAssignment:
    subject_id: str
    role_name: str
    scope: str = "*"

    def __post_init__(self) -> None:
        if not self.subject_id.strip():
            raise ValueError("subject_id cannot be empty.")
        if not self.role_name.strip():
            raise ValueError("role_name cannot be empty.")
        if not self.scope.strip():
            raise ValueError("scope cannot be empty.")
