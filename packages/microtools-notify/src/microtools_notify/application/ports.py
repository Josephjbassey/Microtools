from typing import Protocol

from microtools_notify.domain.entities import Notification


class NotificationSenderPort(Protocol):
    def send(self, notification: Notification) -> None: ...


class NotificationRepositoryPort(Protocol):
    def save(self, notification: Notification) -> Notification: ...

    def list_for_recipient(
        self, recipient: str, limit: int = 50
    ) -> list[Notification]: ...