from django.db import models


class OrganizationModel(models.Model):
    org_id = models.CharField(max_length=64, unique=True)
    name = models.CharField(max_length=128)
    slug = models.SlugField(max_length=128, unique=True)
    owner_id = models.CharField(max_length=128, db_index=True)
    created_at = models.DateTimeField()

    def __str__(self) -> str:
        return self.name


class MembershipModel(models.Model):
    org_id = models.CharField(max_length=64, db_index=True)
    member_id = models.CharField(max_length=128, db_index=True)
    role = models.CharField(max_length=64)
    joined_at = models.DateTimeField()

    class Meta:
        unique_together = (("org_id", "member_id"),)


class InvitationModel(models.Model):
    invite_id = models.CharField(max_length=64, unique=True)
    org_id = models.CharField(max_length=64, db_index=True)
    email = models.EmailField()
    role = models.CharField(max_length=64)
    created_at = models.DateTimeField()
    accepted_at = models.DateTimeField(null=True, blank=True)
