"""Demonstrate shipment tracking using the responses library."""

import responses

from courier_client.client import FastShipClient


@responses.activate
def main() -> None:
    responses.get(
        "https://api.fastship.example/v1/shipments/FS123456789",
        json={
            "awb": "FS123456789",
            "status": "IN_TRANSIT",
            "events": [
                {
                    "ts": "2026-11-22T09:30:00Z",
                    "location": "Chennai Hub",
                    "note": "Picked up",
                },
                {
                    "ts": "2026-11-22T18:10:00Z",
                    "location": "Bengaluru Hub",
                    "note": "Arrived",
                },
            ],
        },
        status=200,
    )

    with FastShipClient(token="demo-token") as client:
        tracking = client.track("FS123456789")
        print(tracking)


if __name__ == "__main__":
    main()
