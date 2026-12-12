class IntegrationError(Exception):
    """Base exception for integration workflow failures."""


class RetryableIntegrationError(IntegrationError):
    """An error that may succeed when retried later."""


class PermanentIntegrationError(IntegrationError):
    """An error that should not be retried without intervention."""
