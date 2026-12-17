"""M8: Demonstrate lazy pagination of shipments."""

import responses

from courier_client.client import FastShipClient


@responses.activate
def main() -> None:
    client = FastShipClient(token="demo-token")

    responses.add(
        responses.GET,
        "https://api.fastship.example/v1/shipments",
        json={
            "items": [
                {
                    "awb": "FS1",
                    "status": "IN_TRANSIT",
                    "eta": "2026-12-20",
                },
                {
                    "awb": "FS2",
                    "status": "IN_TRANSIT",
                    "eta": "2026-12-21",
                },
            ],
            "next_page": 2,
        },
        status=200,
        match=[
            responses.matchers.query_param_matcher(
                {"page": "1", "page_size": "2", "status": "IN_TRANSIT"}
            )
        ],
    )

    responses.add(
        responses.GET,
        "https://api.fastship.example/v1/shipments",
        json={
            "items": [
                {
                    "awb": "FS3",
                    "status": "IN_TRANSIT",
                    "eta": "2026-12-22",
                }
            ],
            "next_page": None,
        },
        status=200,
        match=[
            responses.matchers.query_param_matcher(
                {"page": "2", "page_size": "2", "status": "IN_TRANSIT"}
            )
        ],
    )

    print("M8: SHIPMENT PAGINATION DEMO\n")

    shipments = client.iter_shipments(
        status="IN_TRANSIT",
        page_size=2,
    )

    for shipment in shipments:
        print(
            f"AWB: {shipment.awb}, "
            f"Status: {shipment.status}, "
            f"ETA: {shipment.eta}"
        )

    print(f"\nTotal API requests: {len(responses.calls)}")
    print("\nM8 DEMO COMPLETED")

    client.close()


if __name__ == "__main__":
    main()
