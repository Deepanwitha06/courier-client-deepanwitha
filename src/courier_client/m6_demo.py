"""M6: Demonstrate centralized HTTP error handling."""

import responses

from courier_client import client as client_module
from courier_client.client import FastShipClient
from courier_client.errors import (
    CourierError,
    RateLimited,
    ValidationFailed,
)
from courier_client.retry import wait_before_retry as original_wait_before_retry


BASE_URL = "https://api.fastship.example/v1"


def no_wait_before_retry(
    attempt: int,
    retry_after: int | None = None,
) -> float:
    """Calculate retry delay without actually waiting."""

    return original_wait_before_retry(
        attempt,
        retry_after=retry_after,
        sleep_func=lambda delay: None,
    )


@responses.activate
def demonstrate_http_errors() -> None:
    """Demonstrate HTTP status codes mapped to courier exceptions."""

    # Prevent actual waiting during this demonstration.
    client_module.wait_before_retry = no_wait_before_retry

    client = FastShipClient(token="demo-token")

    examples = [
        ("/demo/400", 400, {"error": {"message": "Bad request"}}),
        ("/demo/401", 401, {"error": {"message": "Invalid token"}}),
        (
            "/shipments/FS404",
            404,
            {"error": {"message": "Shipment not found"}},
        ),
        (
            "/shipments/FS409",
            409,
            {
                "error": {
                    "code": "ALREADY_PICKED_UP",
                    "message": "Shipment already picked up",
                }
            },
        ),
        (
            "/demo/422",
            422,
            {
                "error": {
                    "message": "Validation failed",
                    "fields": {"phone": "must be 10 digits"},
                }
            },
        ),
        (
            "/demo/429",
            429,
            {"error": {"message": "Too many requests"}},
        ),
        (
            "/demo/503",
            503,
            {"error": {"message": "Service temporarily unavailable"}},
        ),
    ]

    for path, status, payload in examples:
        headers = {"Retry-After": "30"} if status == 429 else {}

        responses.add(
            responses.GET,
            f"{BASE_URL}{path}",
            json=payload,
            status=status,
            headers=headers,
        )

    print("M6: HTTP ERROR HANDLING DEMO\n")

    try:
        for path, status, _ in examples:
            try:
                client.request("GET", path)

            except CourierError as exc:
                print(f"HTTP {status}: {type(exc).__name__}: {exc}")

                if isinstance(exc, ValidationFailed):
                    print("Field errors:", exc.field_errors)

                if isinstance(exc, RateLimited):
                    print("Retry after:", exc.retry_after, "seconds")

    finally:
        client.close()


if __name__ == "__main__":
    demonstrate_http_errors()
