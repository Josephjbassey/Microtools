from microtools_rbac.django_app.models import RoleAssignmentModel, RoleModel
from microtools_rbac.domain.entities import Role, RoleAssignment


class DjangoRbacRepository:
    def save_role(self, role: Role) -> Role:
        row, _ = RoleModel.objects.update_or_create(
            name=role.name,
            defaults={"permissions": sorted(role.permissions)},
        )
        return Role(name=row.name, permissions=frozenset(row.permissions))

    def get_role(self, name: str) -> Role | None:
        row = RoleModel.objects.filter(name=name).first()
        if row is None:
            return None
        return Role(name=row.name, permissions=frozenset(row.permissions))

    def assign_role(self, assignment: RoleAssignment) -> RoleAssignment:
        row, _ = RoleAssignmentModel.objects.get_or_create(
            subject_id=assignment.subject_id,
            role_name=assignment.role_name,
            scope=assignment.scope,
        )
        return RoleAssignment(
            subject_id=row.subject_id,
            role_name=row.role_name,
            scope=row.scope,
        )

    def list_assignments(self, subject_id: str) -> list[RoleAssignment]:
        rows = RoleAssignmentModel.objects.filter(subject_id=subject_id)
        return [
            RoleAssignment(
                subject_id=r.subject_id,
                role_name=r.role_name,
                scope=r.scope,
            )
            for r in rows
        ]
