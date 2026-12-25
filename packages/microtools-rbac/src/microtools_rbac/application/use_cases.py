from dataclasses import dataclass

from microtools_core.domain.events import DomainEvent
from microtools_core.ports.event_bus import EventBusPort

from microtools_rbac.application.ports import RbacRepositoryPort
from microtools_rbac.domain.entities import Role, RoleAssignment


@dataclass(frozen=True)
class AssignRoleCommand:
    subject_id: str
    role_name: str
    scope: str = "*"


class AssignRoleUseCase:
    def __init__(
        self,
        repo: RbacRepositoryPort,
        event_bus: EventBusPort | None = None,
    ) -> None:
        self._repo = repo
        self._event_bus = event_bus

    def execute(self, cmd: AssignRoleCommand) -> RoleAssignment:
        role = self._repo.get_role(cmd.role_name)
        if role is None:
            raise ValueError(f"Role '{cmd.role_name}' does not exist.")
        assignment = self._repo.assign_role(
            RoleAssignment(
                subject_id=cmd.subject_id,
                role_name=cmd.role_name,
                scope=cmd.scope,
            )
        )
        if self._event_bus is not None:
            self._event_bus.publish(
                DomainEvent(
                    name="rbac.role_assigned",
                    payload={
                        "subject_id": assignment.subject_id,
                        "role_name": assignment.role_name,
                        "scope": assignment.scope,
                    },
                    source_plugin="rbac",
                )
            )
        return assignment


class CheckPermissionUseCase:
    def __init__(self, repo: RbacRepositoryPort) -> None:
        self._repo = repo

    def execute(self, subject_id: str, permission: str, scope: str = "*") -> bool:
        assignments = self._repo.list_assignments(subject_id)
        for assignment in assignments:
            if assignment.scope not in ("*", scope):
                continue
            role = self._repo.get_role(assignment.role_name)
            if role is not None and (
                permission in role.permissions or "*" in role.permissions
            ):
                return True
        return False


def ensure_role(repo: RbacRepositoryPort, name: str, permissions: frozenset[str]) -> Role:
    existing = repo.get_role(name)
    if existing is not None:
        return existing
    return repo.save_role(Role(name=name, permissions=permissions))
