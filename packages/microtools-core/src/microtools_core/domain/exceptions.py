class MicrotoolsError(Exception):
    """Base exception for all Microtools errors."""


class PluginAlreadyRegisteredError(MicrotoolsError):
    """Raised when registering a plugin name that is already registered."""


class PluginNotFoundError(MicrotoolsError):
    """Raised when looking up a plugin that has not been registered."""