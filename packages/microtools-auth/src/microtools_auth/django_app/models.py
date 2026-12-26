from django.db import models


class MagicLinkTokenModel(models.Model):
    token_id = models.CharField(max_length=64, unique=True)
    email = models.EmailField(db_index=True)
    token_hash = models.CharField(max_length=64, unique=True)
    expires_at = models.DateTimeField(db_index=True)
    used_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ("-expires_at",)

    def __str__(self) -> str:
        return f"MagicLink({self.email})"


class ApiKeyModel(models.Model):
    key_id = models.CharField(max_length=64, unique=True)
    owner_id = models.CharField(max_length=128, db_index=True)
    name = models.CharField(max_length=128)
    key_prefix = models.CharField(max_length=16, db_index=True)
    key_hash = models.CharField(max_length=64, unique=True)
    created_at = models.DateTimeField(db_index=True)
    revoked_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ("-created_at",)

    def __str__(self) -> str:
        return f"ApiKey({self.key_prefix}... - {self.name})"


class AuthUserModel(models.Model):
    user_id = models.CharField(max_length=64, unique=True)
    email = models.EmailField(unique=True)
    password_hash = models.CharField(max_length=255)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField()

    def __str__(self) -> str:
        return self.email


class PasswordResetTokenModel(models.Model):
    token_id = models.CharField(max_length=64, unique=True)
    user_id = models.CharField(max_length=64, db_index=True)
    token_hash = models.CharField(max_length=64, unique=True)
    expires_at = models.DateTimeField()
    used_at = models.DateTimeField(null=True, blank=True)
