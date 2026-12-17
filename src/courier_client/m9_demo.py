"""M9: Command-line interface and logging demonstration."""

import os

import responses

from courier_client.cli import main
from courier_client.client import FastShipClient

BASE_URL = FastShipClient.DEFAULT_BASE_URL


@responses.activate
def run_demo() -> None:
    """Demonstrate CLI commands with mocked API responses."""

    os.environ["FASTSHIP_TOKEN"] = "demo-token"

    print("\nM9: COMMAND LINE AND LOGGING DEMO\n")

    # DEMO 1: Track shipment
    print("DEMO 1: TRACK SHIPMENT")

    responses.add(
        responses.GET,
        f"{BASE_URL}/shipments/FS123456789",
        json={
            "awb": "FS123456789",
            "status": "IN_TRANSIT",
            "events": [
                {
                    "note": "Shipment picked up",
                    "location": "Chennai",
                },
                {
                    "note": "Arrived at Bengaluru Hub",
                    "location": "Bengaluru",
                },
            ],
        },
        status=200,
        headers={"X-Request-ID": "REQ-TRACK-001"},
    )

    exit_code = main(["track", "FS123456789"])
    print(f"Exit code: {exit_code}\n")

    # DEMO 2: Cancel shipment
    print("DEMO 2: CANCEL SHIPMENT")

    responses.add(
        responses.DELETE,
        f"{BASE_URL}/shipments/FS123456789",
        status=204,
        headers={"X-Request-ID": "REQ-CANCEL-001"},
    )

    exit_code = main(["cancel", "FS123456789"])
    print(f"Exit code: {exit_code}\n")

    # DEMO 3: List shipments
    print("DEMO 3: LIST SHIPMENTS")

    responses.add(
        responses.GET,
        f"{BASE_URL}/shipments",
        json={
            "items": [
                {
                    "awb": "FS1001",
                    "status": "IN_TRANSIT",
                    "eta": "2026-12-20",
                },
                {
                    "awb": "FS1002",
                    "status": "IN_TRANSIT",
                    "eta": "2026-12-21",
                },
            ],
            "next_page": None,
        },
        status=200,
        headers={"X-Request-ID": "REQ-LIST-001"},
    )

    exit_code = main(["list", "--status", "IN_TRANSIT"])
    print(f"Exit code: {exit_code}\n")

    # DEMO 4: Shipment not found
    print("DEMO 4: HANDLE SHIPMENT NOT FOUND")

    responses.add(
        responses.GET,
        f"{BASE_URL}/shipments/FS000000000",
        json={
            "error": {
                "message": "Shipment not found",
            }
        },
        status=404,
        headers={"X-Request-ID": "REQ-ERROR-001"},
    )

    exit_code = main(["track", "FS000000000"])
    print(f"Exit code: {exit_code}\n")

    print("M9 DEMO COMPLETED")

    os.environ.pop("FASTSHIP_TOKEN", None)


if __name__ == "__main__":
    run_demo()
