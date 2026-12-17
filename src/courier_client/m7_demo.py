"""M7: Demonstrate retries and exponential backoff."""

from collections.abc import Callable

import requests
import responses

from courier_client import client as client_module
from courier_client.client import FastShipClient
from courier_client.errors import ServerError
from courier_client.retry import wait_before_retry as original_wait_before_retry

BASE_URL = "https://api.fastship.example/v1"

# Store the simulated waiting times.
waits: list[float] = []


def no_wait_before_retry(
    attempt: int,
    retry_after: int | None = None,
    sleep_func: Callable[[float], None] = lambda delay: None,
    random_func: Callable[[float, float], float] = lambda low, high: 1.0,
) -> float:
    """Record the delay without actually sleeping."""

    return original_wait_before_retry(
        attempt,
        retry_after=retry_after,
        sleep_func=lambda delay: waits.append(delay),
        random_func=lambda low, high: 1.0,
    )


@responses.activate
def main() -> None:
    """Run the M7 retry demonstration."""

    print("M7: RETRIES AND EXPONENTIAL BACKOFF DEMO\n")

    client = FastShipClient(token="demo-token")

    # Replace the waiting function only for this demo.
    client_module.wait_before_retry = no_wait_before_retry

    try:
        # --------------------------------------------------
        # DEMO 1: Retry temporary server errors
        # --------------------------------------------------

        print("DEMO 1: RETRY AFTER SERVER ERRORS")

        tracking_url = f"{BASE_URL}/shipments/FS123456789"

        responses.add(
            responses.GET,
            tracking_url,
            status=503,
        )

        responses.add(
            responses.GET,
            tracking_url,
            status=503,
        )

        responses.add(
            responses.GET,
            tracking_url,
            json={
                "awb": "FS123456789",
                "status": "IN_TRANSIT",
                "events": [
                    {
                        "note": "Shipment reached sorting facility",
                        "location": "Chennai",
                    }
                ],
            },
            status=200,
        )

        response = client.request(
            "GET",
            "/shipments/FS123456789",
        )

        print(f"Final response: HTTP {response.status_code}")
        print(f"Total attempts: {len(responses.calls)}")
        print(f"Waiting times: {waits}\n")

        # --------------------------------------------------
        # DEMO 2: Respect Retry-After header
        # --------------------------------------------------

        print("DEMO 2: RESPECT RETRY-AFTER HEADER")

        waits.clear()

        rate_limit_url = f"{BASE_URL}/shipments/rate-limit-demo"

        responses.add(
            responses.GET,
            rate_limit_url,
            status=429,
            headers={"Retry-After": "5"},
        )

        responses.add(
            responses.GET,
            rate_limit_url,
            json={"status": "SUCCESS"},
            status=200,
        )

        response = client.request(
            "GET",
            "/shipments/rate-limit-demo",
        )

        print(f"Final response: HTTP {response.status_code}")
        print(f"Waiting times: {waits}\n")

        # --------------------------------------------------
        # DEMO 3: POST with Idempotency-Key
        # --------------------------------------------------

        print("DEMO 3: RETRY POST WITH IDEMPOTENCY KEY")

        waits.clear()

        safe_post_url = f"{BASE_URL}/shipments/safe-post-demo"

        responses.add(
            responses.POST,
            safe_post_url,
            status=503,
        )

        responses.add(
            responses.POST,
            safe_post_url,
            json={"awb": "FS987654321"},
            status=201,
        )

        response = client.request(
            "POST",
            "/shipments/safe-post-demo",
            json={"order_id": "ORDER-101"},
            headers={"Idempotency-Key": "ORDER-101"},
        )

        print(f"Final response: HTTP {response.status_code}")
        print(f"Total attempts: {len(responses.calls)}\n")

        # --------------------------------------------------
        # DEMO 4: POST without Idempotency-Key
        # --------------------------------------------------

        print("DEMO 4: DO NOT RETRY POST WITHOUT IDEMPOTENCY KEY")

        unsafe_post_url = f"{BASE_URL}/shipments/unsafe-post-demo"

        responses.add(
            responses.POST,
            unsafe_post_url,
            status=503,
        )

        responses.add(
            responses.POST,
            unsafe_post_url,
            json={"awb": "FS111222333"},
            status=201,
        )

        calls_before = len(responses.calls)

        try:
            client.request(
                "POST",
                "/shipments/unsafe-post-demo",
                json={"order_id": "ORDER-102"},
            )
        except ServerError as exc:
            print(f"Expected exception: {type(exc).__name__}")
            print(f"Attempts: {len(responses.calls) - calls_before}")
            print("The second response was not requested.\n")

        print("M7 DEMO COMPLETED")
        # --------------------------------------------------
        # DEMO 5: Retry connection errors
        # --------------------------------------------------

        print("DEMO 5: RETRY CONNECTION ERRORS")

        waits.clear()

        connection_url = f"{BASE_URL}/shipments/connection-demo"

        responses.add(
            responses.GET,
            connection_url,
            body=requests.exceptions.ConnectionError("Connection lost"),
        )

        responses.add(
            responses.GET,
            connection_url,
            body=requests.exceptions.ConnectionError("Connection lost"),
        )

        responses.add(
            responses.GET,
            connection_url,
            json={"status": "SUCCESS"},
            status=200,
        )

        calls_before = len(responses.calls)

        response = client.request(
            "GET",
            "/shipments/connection-demo",
        )

        attempts = len(responses.calls) - calls_before

        print(f"Final response: HTTP {response.status_code}")
        print(f"Total attempts: {attempts}")
        print(f"Waiting times: {waits}\n")

        # --------------------------------------------------
        # DEMO 6: Retry request timeouts
        # --------------------------------------------------

        print("DEMO 6: RETRY REQUEST TIMEOUTS")

        waits.clear()

        timeout_url = f"{BASE_URL}/shipments/timeout-demo"

        responses.add(
            responses.GET,
            timeout_url,
            body=requests.exceptions.Timeout("Request timed out"),
        )

        responses.add(
            responses.GET,
            timeout_url,
            body=requests.exceptions.Timeout("Request timed out"),
        )

        responses.add(
            responses.GET,
            timeout_url,
            json={"status": "SUCCESS"},
            status=200,
        )

        calls_before = len(responses.calls)

        response = client.request(
            "GET",
            "/shipments/timeout-demo",
        )

        attempts = len(responses.calls) - calls_before

        print(f"Final response: HTTP {response.status_code}")
        print(f"Total attempts: {attempts}")
        print(f"Waiting times: {waits}\n")

        print("M7 DEMO COMPLETED")

    finally:
        # Restore the original waiting function.
        client_module.wait_before_retry = original_wait_before_retry
        client.close()


if __name__ == "__main__":
    main()
