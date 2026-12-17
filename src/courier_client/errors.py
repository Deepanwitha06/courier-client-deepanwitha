"""Custom exceptions for the courier client."""

""" M6: All erros should be derived from CourierError"""


from typing import Any


class CourierError(Exception):
    """Base exception class"""


class BadRequest(CourierError):
    """Raised when the server rejects a bad request."""


class AuthenticationError(CourierError):
    """Raised when authentication or authorization fails."""


class ShipmentNotFound(CourierError):
    """Raised when a shipment AWB does not exist."""

    def __init__(self, awb: str | None = None, message: str | None = None) -> None:
        self.awb = awb
        error_message = message or (
            f"AWB {awb} not found" if awb else "Shipment not found"
        )
        super().__init__(error_message)


class ConflictError(CourierError):
    """Raised when the request conflicts with the shipment's current state."""


class CancellationNotAllowed(ConflictError):
    """when cancel comes. shipment already picked up then this raises"""

    def __init__(self, awb: str | None = None) -> None:
        self.awb = awb
        super().__init__("Shipment already picked up ")


class ValidationFailed(CourierError):
    """Raised when the request data fails server-side validation."""

    def __init__(
        self,
        field_errors: dict[str, Any] | None = None,
        message: str = "Request Validation error",
    ) -> None:
        self.field_errors = field_errors or {}
        super().__init__(message)


class RateLimited(CourierError):
    """Raised when the API rate limit has been exceeded."""

    def __init__(
        self, retry_after: int | None = None, message: str = "Too many requests"
    ) -> None:
        self.retry_after = retry_after
        super().__init__(message)


class ServerError(CourierError):
    """Raised when the API encounters a server-side error."""


class UpstreamTimeout(CourierError):
    """Raised when the API request times out."""


class UpstreamUnavailable(CourierError):
    """Raised when the API cannot be reached."""
