from django.db import models


class RoleModel(models.Model):
    name = models.CharField(max_length=64, unique=True)
    permissions = models.JSONField(default=list, blank=True)

    class Meta:
        ordering = ("name",)

    def __str__(self) -> str:
        return self.name


class RoleAssignmentModel(models.Model):
    subject_id = models.CharField(max_length=128, db_index=True)
    role_name = models.CharField(max_length=64, db_index=True)
    scope = models.CharField(max_length=128, default="*")

    class Meta:
        unique_together = (("subject_id", "role_name", "scope"),)

    def __str__(self) -> str:
        return f"{self.subject_id} -> {self.role_name} ({self.scope})"
