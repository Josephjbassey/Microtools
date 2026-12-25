from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Organization:
    org_id: str
    name: str
    slug: str
    owner_id: str
    created_at: datetime

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValueError("Organization name cannot be empty.")
        if not self.slug.strip():
            raise ValueError("Organization slug cannot be empty.")


@dataclass(frozen=True)
class Membership:
    org_id: str
    member_id: str
    role: str
    joined_at: datetime


@dataclass(frozen=True)
class Invitation:
    invite_id: str
    org_id: str
    email: str
    role: str
    created_at: datetime
    accepted_at: datetime | None = None
