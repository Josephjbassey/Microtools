from datetime import datetime

from microtools_auth.django_app.models import ApiKeyModel, MagicLinkTokenModel
from microtools_auth.domain.entities import ApiKey, MagicLinkToken


class DjangoMagicLinkRepository:
    @staticmethod
    def _to_entity(row: MagicLinkTokenModel) -> MagicLinkToken:
        return MagicLinkToken(
            token_id=row.token_id,
            email=row.email,
            token_hash=row.token_hash,
            expires_at=row.expires_at,
            used_at=row.used_at,
        )

    def save(self, token: MagicLinkToken) -> MagicLinkToken:
        row = MagicLinkTokenModel.objects.create(
            token_id=token.token_id,
            email=token.email,
            token_hash=token.token_hash,
            expires_at=token.expires_at,
            used_at=token.used_at,
        )
        return self._to_entity(row)

    def get_by_hash(self, token_hash: str) -> MagicLinkToken | None:
        row = MagicLinkTokenModel.objects.filter(token_hash=token_hash).first()
        return self._to_entity(row) if row is not None else None

    def mark_used(self, token_id: str, used_at: datetime) -> None:
        MagicLinkTokenModel.objects.filter(token_id=token_id).update(used_at=used_at)


class DjangoApiKeyRepository:
    @staticmethod
    def _to_entity(row: ApiKeyModel) -> ApiKey:
        return ApiKey(
            key_id=row.key_id,
            owner_id=row.owner_id,
            name=row.name,
            key_prefix=row.key_prefix,
            key_hash=row.key_hash,
            created_at=row.created_at,
            revoked_at=row.revoked_at,
        )

    def save(self, api_key: ApiKey) -> ApiKey:
        row = ApiKeyModel.objects.create(
            key_id=api_key.key_id,
            owner_id=api_key.owner_id,
            name=api_key.name,
            key_prefix=api_key.key_prefix,
            key_hash=api_key.key_hash,
            created_at=api_key.created_at,
            revoked_at=api_key.revoked_at,
        )
        return self._to_entity(row)

    def get_by_hash(self, key_hash: str) -> ApiKey | None:
        row = ApiKeyModel.objects.filter(key_hash=key_hash).first()
        return self._to_entity(row) if row is not None else None

    def revoke(self, key_id: str, revoked_at: datetime) -> None:
        ApiKeyModel.objects.filter(key_id=key_id).update(revoked_at=revoked_at)
from django.contrib.auth.hashers import check_password, make_password

from microtools_auth.django_app.models import AuthUserModel, PasswordResetTokenModel
from microtools_auth.domain.entities import AuthUser, PasswordResetToken


class DjangoPasswordHasher:
    def hash(self, raw_password: str) -> str:
        return make_password(raw_password)

    def verify(self, raw_password: str, password_hash: str) -> bool:
        return check_password(raw_password, password_hash)


class DjangoUserRepository:
    @staticmethod
    def _to_entity(row: AuthUserModel) -> AuthUser:
        return AuthUser(
            user_id=row.user_id,
            email=row.email,
            password_hash=row.password_hash,
            created_at=row.created_at,
            is_active=row.is_active,
        )

    def save(self, user: AuthUser) -> AuthUser:
        row = AuthUserModel.objects.create(
            user_id=user.user_id,
            email=user.email,
            password_hash=user.password_hash,
            is_active=user.is_active,
            created_at=user.created_at,
        )
        return self._to_entity(row)

    def get_by_email(self, email: str) -> AuthUser | None:
        row = AuthUserModel.objects.filter(email=email).first()
        return self._to_entity(row) if row is not None else None

    def get_by_id(self, user_id: str) -> AuthUser | None:
        row = AuthUserModel.objects.filter(user_id=user_id).first()
        return self._to_entity(row) if row is not None else None

    def update_password(self, user_id: str, password_hash: str) -> None:
        AuthUserModel.objects.filter(user_id=user_id).update(password_hash=password_hash)


class DjangoPasswordResetRepository:
    @staticmethod
    def _to_entity(row: PasswordResetTokenModel) -> PasswordResetToken:
        return PasswordResetToken(
            token_id=row.token_id,
            user_id=row.user_id,
            token_hash=row.token_hash,
            expires_at=row.expires_at,
            used_at=row.used_at,
        )

    def save(self, token: PasswordResetToken) -> PasswordResetToken:
        row = PasswordResetTokenModel.objects.create(
            token_id=token.token_id,
            user_id=token.user_id,
            token_hash=token.token_hash,
            expires_at=token.expires_at,
            used_at=token.used_at,
        )
        return self._to_entity(row)

    def get_by_hash(self, token_hash: str) -> PasswordResetToken | None:
        row = PasswordResetTokenModel.objects.filter(token_hash=token_hash).first()
        return self._to_entity(row) if row is not None else None

    def mark_used(self, token_id: str, used_at: datetime) -> None:
        PasswordResetTokenModel.objects.filter(token_id=token_id).update(used_at=used_at)
