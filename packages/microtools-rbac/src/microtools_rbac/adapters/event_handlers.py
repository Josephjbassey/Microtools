from microtools_core.domain.events import DomainEvent
from microtools_core.ports.event_bus import EventHandler

from microtools_rbac.application.ports import RbacRepositoryPort
from microtools_rbac.application.use_cases import (
    AssignRoleCommand,
    AssignRoleUseCase,
    ensure_role,
)


def make_default_role_handler(
    use_case: AssignRoleUseCase,
    repo: RbacRepositoryPort,
    default_role: str = "member",
) -> EventHandler:
    def handle(event: DomainEvent) -> None:
        subject_id = event.payload.get("actor_id") or event.payload.get("email")
        if not isinstance(subject_id, str) or not subject_id.strip():
            return
        ensure_role(repo, default_role, frozenset())
        use_case.execute(AssignRoleCommand(subject_id=subject_id, role_name=default_role))

    return handle
