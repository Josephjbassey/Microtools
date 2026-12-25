from microtools_core.adapters.in_memory_event_bus import InMemoryEventBus
from microtools_core.domain.events import DomainEvent
from microtools_rbac.application.use_cases import (
    AssignRoleCommand,
    AssignRoleUseCase,
    CheckPermissionUseCase,
    ensure_role,
)
from microtools_rbac.domain.entities import Role, RoleAssignment


class InMemoryRbacRepo:
    def __init__(self) -> None:
        self._roles: dict[str, Role] = {}
        self._assignments: list[RoleAssignment] = []

    def save_role(self, role: Role) -> Role:
        self._roles[role.name] = role
        return role

    def get_role(self, name: str) -> Role | None:
        return self._roles.get(name)

    def assign_role(self, assignment: RoleAssignment) -> RoleAssignment:
        self._assignments.append(assignment)
        return assignment

    def list_assignments(self, subject_id: str) -> list[RoleAssignment]:
        return [a for a in self._assignments if a.subject_id == subject_id]


def test_assign_role_and_check_permission() -> None:
    repo = InMemoryRbacRepo()
    bus = InMemoryEventBus()
    events: list[DomainEvent] = []
    bus.subscribe("rbac.role_assigned", events.append)

    ensure_role(repo, "editor", frozenset({"articles:write", "articles:read"}))
    AssignRoleUseCase(repo=repo, event_bus=bus).execute(
        AssignRoleCommand(subject_id="u-1", role_name="editor", scope="org:1")
    )

    checker = CheckPermissionUseCase(repo=repo)
    assert checker.execute("u-1", "articles:write", scope="org:1") is True
    assert checker.execute("u-1", "articles:write", scope="org:2") is False
    assert checker.execute("u-1", "billing:manage", scope="org:1") is False
    assert len(events) == 1
