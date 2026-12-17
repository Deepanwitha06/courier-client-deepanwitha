# Courier Partner Integration Client

A reusable Python client library for integrating with courier partner APIs.

## Project Overview

This project focuses on building a reliable courier integration client
using Python and HTTP communication.

## Milestone 1: Explore HTTP

### Objective

Understand HTTP status codes, request headers, JSON request and response
bodies using the public httpbin.org test server.

### Concepts Covered

- HTTP GET and POST methods
- HTTP status codes
- Response status using response.ok
- Custom request headers
- JSON request and response bodies
- Request timeouts

### Implementation

File: `m1_explore_http.py`

### Execution

```bash
python m1_explore_http.py
```

## M2 – Authenticated Session Client

### Objective

Build a reusable HTTP client using Python's `requests.Session()` to communicate with the FastShip API.

### Concepts Covered

- Python classes and objects
- Constructor (`__init__`)
- Type hints
- HTTP sessions using `requests.Session()`
- Authentication using Bearer tokens
- HTTP request headers
- Environment variables
- Alternative constructors using `@classmethod`
- Properties using `@property`
- Configurable connection and read timeouts
- Generic HTTP request handling
- Context managers and resource cleanup

### Implementation

The `FastShipClient` class provides:

- Reusable authenticated HTTP sessions.
- Bearer token authentication.
- Default request headers.
- Configurable base URL and timeout.
- Environment-based token configuration.
- Generic request handling for HTTP methods.
- Session cleanup using `close()` and context managers.

### Configuration

Set the API token through an environment variable:

```powershell
$env:FASTSHIP_TOKEN="your-token"
```

Or provide the token directly when creating the client.

### Usage

```python
from courier_client import FastShipClient

with FastShipClient.from_env() as client:
    print(client.base_url)
    print(client.timeout)
    print(client.masked_authorization)
```

**Note:** The FastShip base URL is currently a placeholder. Actual API integration will be configured when real API details are available.

## Milestone 3 – Create Shipment

### Objective

Implement shipment creation using an HTTP POST request with a JSON payload and an idempotency key.

### Implementation

Added the following components:

- **`models.py`**
  - `ShipmentRequest`: Dataclass containing shipment request details.
  - `Shipment`: Dataclass representing the shipment response.

- **`client.py`**
  - Implemented `create_shipment(request, idempotency_key)`.
  - Sends a POST request to `/shipments`.
  - Sends shipment details as a JSON payload.
  - Adds the `Idempotency-Key` header.
  - Converts the COD amount (`Decimal`) into a string.
  - Validates the HTTP 201 response.
  - Converts the ETA string into a Python `date` object.
  - Returns a `Shipment` object.

### Sample Request

```python
from decimal import Decimal
from courier_client.models import ShipmentRequest

shipment_request = ShipmentRequest(
    order_id="ORD-1001",
    consignee="Asha",
    phone="9876543210",
    pincode="600001",
    weight_g=750,
    cod_amount=Decimal("499.00"),
)

shipment = client.create_shipment(
    shipment_request,
    idempotency_key="ORD-1001-v1",
)
```

### Sample API Request

```http
POST /shipments
Authorization: Bearer ********
Idempotency-Key: ORD-1001-v1
Content-Type: application/json
```

### Sample API Response

```json
{
  "awb": "FS123456789",
  "status": "CREATED",
  "eta": "2026-11-26"
}
```

### Expected Output

```text
Shipment(awb='FS123456789', status='CREATED', eta=datetime.date(2026, 11, 26))
```

### Demonstration

The optional `m3_demo.py` script demonstrates shipment creation using a mocked API response. It does not make an actual API request.

Run from the project root:

```powershell
$env:PYTHONPATH="src"
python -m courier_client.m3_demo
```

### Key Concept: Idempotency

An idempotency key helps prevent duplicate shipment creation when the same request is retried. Reusing the same key allows the API to recognize repeated requests as the same operation, according to its idempotency policy.

## M4 – Track a Shipment

### Objective

Implement shipment tracking by retrieving shipment details from the FastShip API using an AWB (Air Waybill) number and converting the JSON response into a typed Python object.

### Concepts Covered

- HTTP GET requests.
- JSON response parsing.
- Python dataclasses.
- Custom exception handling.
- HTTP status code handling.
- Mocking HTTP responses using the `responses` library.

### Implementation

**1. Tracking Dataclass**

Added the `Tracking` dataclass in `models.py` to represent shipment tracking information.

Attributes:

- `awb`: Shipment tracking number.
- `status`: Current shipment status.
- `last_event`: Description of the latest tracking event.

**2. ShipmentNotFound Exception**

Added a custom `ShipmentNotFound` exception in `errors.py`.

It is raised when the API returns HTTP 404, indicating that the requested AWB does not exist.

**3. track(awb) Method**

Implemented the `track(awb)` method in `client.py`.

The method:

1. Sends a GET request to `/shipments/{awb}`.
2. Checks whether the response status is 404.
3. Raises `ShipmentNotFound` for an unknown AWB.
4. Parses the JSON response.
5. Retrieves the latest tracking event.
6. Returns the information as a `Tracking` object.

**4. Mocked Demonstration**

Added `m4_demo.py` using the `responses` library and the `@responses.activate` decorator.

The demonstration intercepts the HTTP request and returns a predefined JSON response without contacting a real courier API.

### Sample API Response

```json
{
  "awb": "FS123456789",
  "status": "IN_TRANSIT",
  "events": [
    {
      "ts": "2026-11-22T09:30:00Z",
      "location": "Chennai Hub",
      "note": "Picked up"
    },
    {
      "ts": "2026-11-22T18:10:00Z",
      "location": "Bengaluru Hub",
      "note": "Arrived"
    }
  ]
}
```

### Execution

Run the demonstration from the project root:

```powershell
$env:PYTHONPATH="src"
python -m courier_client.m4_demo
```

### Expected Output

```text
Tracking(awb='FS123456789', status='IN_TRANSIT', last_event='Arrived at Bengaluru Hub')
```

### Files Added or Updated

- `src/courier_client/models.py`
- `src/courier_client/errors.py`
- `src/courier_client/client.py`
- `src/courier_client/m4_demo.py`
- `requirements-dev.txt`
- `README.md`

### Outcome

Successfully implemented shipment tracking with GET requests, JSON parsing, typed dataclasses and custom exception handling. Demonstrated the functionality using mocked HTTP responses.

## Milestone 5 – Update and Cancel Shipment

### Objective

Implement shipment address updates and shipment cancellation using HTTP PUT and DELETE methods.

### Concepts Covered

- HTTP PUT method for updating shipment information.
- HTTP DELETE method for cancelling shipments.
- Sending JSON request bodies using `json=`.
- HTTP response status codes.
- Handling HTTP errors using `response.raise_for_status()`.
- Mocking HTTP requests using the `responses` library.

### Implementation

**1. Update Shipment Address**

Implemented `update_address(awb, address)` in `FastShipClient`.

- HTTP Method: `PUT`
- Endpoint: `/shipments/{awb}/address`
- Request Body: JSON address details.
- Success Response: `200 OK`

Example:

```python
address = {
    "line1": "12 Anna Salai",
    "city": "Chennai",
    "pincode": "600002",
}

client.update_address("FS123456789", address)
```

**2. Cancel Shipment**

Implemented `cancel(awb)` in `FastShipClient`.

- HTTP Method: `DELETE`
- Endpoint: `/shipments/{awb}`
- Success Response: `204 No Content`
- Error Responses: `404 Not Found`, `409 Conflict`

The method uses `response.raise_for_status()` to handle unsuccessful HTTP responses.

**3. Mocked Demonstration**

Created `m5_demo.py` using the `responses` library to simulate:

- Successful address update (200).
- Successful shipment cancellation (204).
- Cancellation conflict (409).

No real courier API requests are made.

### Execution

Run the demonstration from the project root:

```powershell
$env:PYTHONPATH="src"
python -m courier_client.m5_demo
```

### Expected Output

```text
Shipment address updated successfully.
Shipment cancelled successfully.
Cancellation failed: 409 Client Error: Conflict
```

### Files Added / Modified

- `src/courier_client/client.py`
- `src/courier_client/m5_demo.py`
- `README.md`

### Milestone Outcome

Successfully implemented shipment address updates and cancellation using PUT and DELETE requests, with JSON request handling and HTTP error checking.

## Release History

### v0.1.0 – Courier Client Foundation

**Release Date:** December 15, 2026

**Completed Milestones:**

- M1 – Explore HTTP
- M2 – Authenticated Session Client
- M3 – Create Shipment
- M4 – Track Shipment
- M5 – Update and Cancel Shipment

**Features Delivered:**

- HTTP communication using the Requests library.
- Authenticated session management.
- Shipment creation with idempotency support.
- Shipment tracking.
- Delivery address updates.
- Shipment cancellation.
- Mocked API demonstrations using the Responses library.

This release completes the foundational courier client implementation through Milestone 5.


## M6: Error Handling

### Objective
Implement centralized HTTP error handling by mapping API response status codes and network failures to custom exceptions.

### Concepts Covered
- Custom exception classes and inheritance.
- Centralized request handling using `_request()`.
- HTTP status code handling.
- Exception chaining using `raise ... from exc`.
- Handling invalid or non-JSON error responses.
- Extracting error details from API responses.
- Handling rate-limit information using the `Retry-After` header.

### Exception Mapping

| HTTP Status / Error | Custom Exception |
|---|---|
| 400 | `BadRequest` |
| 401, 403 | `AuthenticationError` |
| 404 | `ShipmentNotFound` |
| 409 | `ConflictError` |
| 409 - ALREADY_PICKED_UP | `CancellationNotAllowed` |
| 422 | `ValidationFailed` |
| 429 | `RateLimited` |
| 500, 502, 503, 504 | `ServerError` |
| Request timeout | `UpstreamTimeout` |
| Connection error | `UpstreamUnavailable` |

All custom exceptions inherit from the base `CourierError` class.

### Implementation
- Added custom exception classes in `errors.py`.
- Implemented `_request()` to centralize HTTP request execution and response validation.
- Updated the existing `request()` method to delegate to `_request()`.
- Mapped HTTP status codes to appropriate custom exceptions.
- Extracted error messages and field validation details from API responses.
- Extracted the `Retry-After` header for rate-limit responses.
- Handled timeout and connection errors separately.
- Added safe handling for invalid JSON error responses.

### Demo
Created `m6_demo.py` to demonstrate HTTP error handling using mocked API responses with the `responses` library.

The demonstration covers:
- Bad request
- Authentication failure
- Shipment not found
- Shipment cancellation conflict
- Validation failure
- Rate limiting
- Server error

### Validation
- Black formatting check
- Ruff linting check
- Mypy static type checking

### Outcome
Successfully implemented centralized error handling with custom exceptions for HTTP errors and network failures.

**Note:** Retryable errors are identified in M6. Actual retry logic and exponential backoff are covered in M7.


## M7 · Timeouts and Retries with Exponential Backoff

### Objective

Implement automatic retries for temporary API failures using exponential backoff and jitter. Ensure that requests are retried only when repeating them is safe.

### Concepts Covered

- Retry mechanisms
- Exponential backoff
- Random jitter
- HTTP `Retry-After` header
- Connection errors and request timeouts
- Idempotency and safe request repetition
- Dependency injection for sleep functions

### Retry Configuration

The retry implementation is configured with:

| Configuration | Value |
|---|---|
| Maximum attempts | 3 |
| First retry delay | 0.5 seconds |
| Second retry delay | 1.0 second |
| Jitter | Up to 20% |
| Retry-After | Honored when provided |

### Retry Rules

The client retries the following:

- HTTP 429 – Too Many Requests
- HTTP 502 – Bad Gateway
- HTTP 503 – Service Unavailable
- HTTP 504 – Gateway Timeout
- Connection errors
- Request timeouts

The following methods can be retried:

- GET
- PUT
- DELETE

POST requests are retried only when an `Idempotency-Key` header is provided.

Ordinary 4xx errors are not retried.

### Exponential Backoff

Exponential backoff increases the waiting time between retry attempts.

Example:

| Attempt | Base delay |
|---|---:|
| First retry | 0.5 seconds |
| Second retry | 1.0 second |

Random jitter of up to 20% is applied to avoid multiple clients retrying at exactly the same time.

### Retry-After Header

When the API returns a `Retry-After` header, the client uses the specified waiting time instead of the calculated backoff delay.

Example:

`Retry-After: 5`

The client waits for 5 seconds before retrying.

### Implementation

A separate `retry.py` module contains:

- `MAX_ATTEMPTS`
- `RETRYABLE_STATUS_CODES`
- `RETRYABLE_METHODS`
- `is_retryable_request()`
- `is_retryable_status()`
- `wait_before_retry()`

The `_request()` method in `client.py` integrates retry handling with the centralized exception handling implemented in M6.

The sleep function is injectable, allowing the demo to record waiting times without actually delaying execution.

### Demo Execution

Run the M7 demonstration:

```powershell
python -m courier_client.m7_demo
```

The demo uses mocked HTTP responses through the `responses` library. It does not contact the actual courier API.

### Demonstration Scenarios

1. Temporary server errors: HTTP 503, HTTP 503, then HTTP 200.
2. Rate limiting: HTTP 429 with a `Retry-After` header.
3. POST request with an idempotency key: safely retries.
4. POST request without an idempotency key: does not retry.
5. Connection errors: retries until a successful response.
6. Request timeouts: retries until a successful response.

### Validation

The following commands were executed:

```powershell
python -m black .
python -m ruff check .
python -m mypy src
python -m courier_client.m7_demo
```

All six M7 demonstration scenarios completed successfully.

### Outcome

Implemented automatic retry handling with exponential backoff, jitter, `Retry-After` support, connection-error handling, timeout handling, and idempotency-based POST retry protection.

**Note:** M7 completes the retry functionality.

## M8: Shipment Pagination

### Objective
Implement lazy pagination to retrieve shipments page by page without loading all shipments into memory.

### Concepts Covered
- API pagination
- Query parameters
- Python generators
- `yield` keyword
- Lazy evaluation
- Constant memory usage
- Converting API responses into dataclass objects

### API Endpoint
`GET /shipments`

Query parameters:
- `status`: Filter shipments by status.
- `page`: Current page number.
- `page_size`: Number of shipments per page.

### Implementation
Implemented `iter_shipments(status=None, page_size=100)` in `FastShipClient`.

The method:
1. Starts fetching from page 1.
2. Sends GET requests with pagination query parameters.
3. Retrieves shipment records from the `items` field.
4. Converts each record into a `Shipment` dataclass object.
5. Uses `yield` to return shipments one at a time.
6. Continues fetching pages using `next_page`.
7. Stops when `next_page` is `None`.

### Demo
Run the pagination demonstration:

`python -m courier_client.m8_demo`

The demo uses mocked API responses and demonstrates:
- Retrieving shipments from page 1.
- Following the next-page link to page 2.
- Returning three shipment objects.
- Stopping when no next page is available.

### Validation
- Black formatting
- Ruff linting
- Mypy type checking
- M7 retry demonstration
- M8 pagination demonstration

### Outcome
Successfully implemented lazy shipment pagination using a Python generator. Shipments are processed one at a time, helping avoid loading large API responses into memory.

