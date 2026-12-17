"""Authenticated HTTP session client for the FastShip API."""

import logging
import os
import time
import uuid
from datetime import date
from typing import Any

import requests

from courier_client.errors import *
from courier_client.models import Shipment, ShipmentRequest, Tracking
from courier_client.retry import (
    MAX_ATTEMPTS,
    is_retryable_request,
    is_retryable_status,
    wait_before_retry,
)

logger = logging.getLogger(__name__)


class FastShipClient:

    DEFAULT_BASE_URL = "https://api.fastship.example/v1"
    DEFAULT_TIMEOUT = (3.05, 10)
    USER_AGENT = "courier-client/0.1.0"

    def __init__(
        self,
        token: str | None = None,
        base_url: str = DEFAULT_BASE_URL,
        timeout: tuple[float, float] = DEFAULT_TIMEOUT,
    ) -> None:

        token = token or os.getenv("FASTSHIP_TOKEN")
        if not token:
            raise ValueError("Fastship API token is required")

        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update(
            {
                "Authorization": f"Bearer {token}",
                "Accept": "application/json",
                "User-Agent": self.USER_AGENT,
            }
        )

    @classmethod
    def from_env(
        cls,
        base_url: str = DEFAULT_BASE_URL,
        timeout: tuple[float, float] = DEFAULT_TIMEOUT,
    ) -> "FastShipClient":

        return cls(base_url=base_url, timeout=timeout)

    @property
    def masked_authorization(self) -> str:
        return "Bearer ********"

    def request(
        self,
        method: str,
        path: str,
        *,
        timeout: tuple[float, float] | None = None,
        **kwargs: Any,
    ) -> requests.Response:
        """Send a request through the centralized error handler."""

        return self._request(
            method,
            path,
            timeout=timeout,
            **kwargs,
        )

    def _request(
        self,
        method: str,
        path: str,
        *,
        timeout: tuple[float, float] | None = None,
        **kwargs: Any,
    ) -> requests.Response:
        """Send an HTTP request with retries, logging and error handling."""

        url = f"{self.base_url}/{path.lstrip('/')}"

        # M7: Retry logic
        request_headers = kwargs.get("headers", {})
        retry_allowed = is_retryable_request(method, request_headers)
        response = None

        for attempt in range(1, MAX_ATTEMPTS + 1):

            # M9: Start measuring request duration
            start_time = time.perf_counter()

            try:
                response = self.session.request(
                    method=method,
                    url=url,
                    timeout=timeout if timeout is not None else self.timeout,
                    **kwargs,
                )

            except requests.exceptions.Timeout as exc:

                duration_ms = (time.perf_counter() - start_time) * 1000
                request_id = str(uuid.uuid4())

                logger.info(
                    "HTTP %s %s status=ERROR duration_ms=%.2f request_id=%s",
                    method.upper(),
                    path,
                    duration_ms,
                    request_id,
                )

                if retry_allowed and attempt < MAX_ATTEMPTS:
                    wait_before_retry(attempt)
                    continue

                raise UpstreamTimeout("Courier API is unavailable") from exc

            except requests.exceptions.ConnectionError as exc:

                duration_ms = (time.perf_counter() - start_time) * 1000
                request_id = str(uuid.uuid4())

                logger.info(
                    "HTTP %s %s status=ERROR duration_ms=%.2f request_id=%s",
                    method.upper(),
                    path,
                    duration_ms,
                    request_id,
                )

                if retry_allowed and attempt < MAX_ATTEMPTS:
                    wait_before_retry(attempt)
                    continue

                raise UpstreamUnavailable("Courier API is unavailable") from exc

            # M9: Log every HTTP response, including retry responses
            duration_ms = (time.perf_counter() - start_time) * 1000
            request_id = response.headers.get("X-Request-ID") or str(uuid.uuid4())

            logger.info(
                "HTTP %s %s status=%s duration_ms=%.2f request_id=%s",
                method.upper(),
                path,
                response.status_code,
                duration_ms,
                request_id,
            )

            # M7: Retry temporary HTTP errors
            if (
                is_retryable_status(response.status_code)
                and retry_allowed
                and attempt < MAX_ATTEMPTS
            ):
                retry_after_header = response.headers.get("Retry-After")

                try:
                    retry_after = (
                        int(retry_after_header)
                        if retry_after_header is not None
                        else None
                    )
                except ValueError:
                    retry_after = None

                wait_before_retry(
                    attempt,
                    retry_after=retry_after,
                )
                continue

            break

        if response is None:
            raise CourierError("Courier API request failed")

        # Below 400 includes informational, success and redirection
        if response.status_code < 400:
            return response

        try:
            payload = response.json()
        except ValueError:
            payload = {}

        if isinstance(payload, dict):
            error_info = payload.get("error", {})
        else:
            error_info = {}

        if not isinstance(error_info, dict):
            error_info = {}

        message = error_info.get("message")
        if not isinstance(message, str) or not message:
            message = f"HTTP {response.status_code} error"

        error_code = error_info.get("code")

        path_parts = path.strip("/").split("/")
        awb = (
            path_parts[1]
            if len(path_parts) > 1 and path_parts[0] == "shipments"
            else ""
        )

        status = response.status_code

        if status == 400:
            raise BadRequest(message)

        if status in (401, 403):
            raise AuthenticationError(message)

        if status == 404:
            raise ShipmentNotFound(awb, message)

        if status == 409:
            if error_code == "ALREADY_PICKED_UP":
                raise CancellationNotAllowed(awb)
            raise ConflictError(message)

        if status == 422:
            field_errors = error_info.get("fields", {})
            if not isinstance(field_errors, dict):
                field_errors = {}

            raise ValidationFailed(
                field_errors=field_errors,
                message=message,
            )

        if status == 429:
            retry_after_header = response.headers.get("Retry-After")

            try:
                retry_after = (
                    int(retry_after_header) if retry_after_header is not None else None
                )
            except ValueError:
                retry_after = None

            raise RateLimited(
                retry_after=retry_after,
                message=message,
            )

        if status in (500, 502, 503, 504):
            raise ServerError(message)

        raise CourierError(message)

    def close(self) -> None:
        self.session.close()

    def __enter__(self):
        return self

    def __exit__(
        self,
        exc_type: object,
        exc_value: object,
        traceback: object,
    ) -> None:
        self.close()

    """ MILESTONE 3: CREATE_SHIPMENT """

    def create_shipment(
        self,
        request: ShipmentRequest,
        idempotency_key: str,
    ) -> Shipment:
        """Create a shipment using the courier API."""

        payload = {
            "order_id": request.order_id,
            "consignee": request.consignee,
            "phone": request.phone,
            "pincode": request.pincode,
            "weight_g": request.weight_g,
            "cod_amount": str(request.cod_amount),
        }

        response = self.request(
            "POST",
            "/shipments",
            json=payload,
            headers={
                "Idempotency-Key": idempotency_key,
            },
        )

        if response.status_code != 201:
            response.raise_for_status()
            raise RuntimeError(f"Expected HTTP 201, received {response.status_code}")

        data = response.json()

        return Shipment(
            awb=data["awb"],
            status=data["status"],
            eta=date.fromisoformat(data["eta"]),
        )

    """ MILESTONE 4: TRACKING """

    def track(self, awb: str) -> Tracking:
        """Retrieve tracking details for a shipment."""

        response = self.request("GET", f"/shipments/{awb}")
        response.raise_for_status()

        data = response.json()
        events = data["events"]
        latest_event = events[-1]

        return Tracking(
            awb=data["awb"],
            status=data["status"],
            last_event=f"{latest_event['note']} at {latest_event['location']}",
        )

    """ MILESTONE 5: UPDATE ADDRESS AND CANCEL """

    def update_address(self, awb: str, address: dict[str, str]) -> None:
        """Update the delivery address of a shipment."""

        response = self.request(
            "PUT",
            f"/shipments/{awb}/address",
            json=address,
        )

        response.raise_for_status()

    def cancel(self, awb: str) -> None:
        """Cancel a shipment."""

        response = self.request("DELETE", f"/shipments/{awb}")
        response.raise_for_status()

    """ MILESTONE 8: PAGINATION """

    def iter_shipments(
        self,
        status: str | None = None,
        page_size: int = 100,
    ):
        """Retrieve shipments page by page using lazy pagination."""

        page = 1

        while True:
            params: dict[str, Any] = {
                "page": page,
                "page_size": page_size,
            }

            if status is not None:
                params["status"] = status

            response = self.request(
                "GET",
                "/shipments",
                params=params,
            )

            data = response.json()

            for item in data["items"]:
                yield Shipment(
                    awb=item["awb"],
                    status=item["status"],
                    eta=date.fromisoformat(item["eta"]),
                )

            next_page = data.get("next_page")

            if next_page is None:
                break

            page = next_page


""" Milestone 2: Practice input

client = FastShipClient(token="my-token")
print(client.masked_authorization)

with FastShipClient.from_env() as client:
    print(client.masked_authorization)
    print(client.base_url)
    print(client.timeout)

client.close()

Milestone 2: Sample input

client = FastShipClient.from_env()
print(client.session.headers["User-Agent"])
print(client.session.headers["Authorization"])

Milestone 3: Sample input in m3_demo.py
"""
