from dataclasses import dataclass


@dataclass(frozen=True)
class NotificationTemplate:
    name: str
    subject: str
    body: str

    def render(self, context: dict[str, str]) -> tuple[str, str]:
        return self.subject.format_map(context), self.body.format_map(context)


BUILTIN_TEMPLATES: dict[str, NotificationTemplate] = {
    "welcome": NotificationTemplate(
        name="welcome",
        subject="Welcome to {app_name}",
        body="Hi {name},\n\nWelcome to {app_name}! Your account is ready.",
    ),
    "magic_link": NotificationTemplate(
        name="magic_link",
        subject="Your sign-in link for {app_name}",
        body="Click to sign in (expires in {ttl_minutes} minutes): {url}",
    ),
    "otp": NotificationTemplate(
        name="otp",
        subject="Your verification code: {code}",
        body="Use code {code} to verify your {app_name} session. Do not share it.",
    ),
    "password_reset": NotificationTemplate(
        name="password_reset",
        subject="Reset your {app_name} password",
        body="Reset your password using this link: {url}",
    ),
    "org_invite": NotificationTemplate(
        name="org_invite",
        subject="You were invited to {org_name}",
        body="You have been invited to join {org_name} as {role}. Accept: {url}",
    ),
}
