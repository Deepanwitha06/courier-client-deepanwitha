"""
Demonstrate 2 actions:
             Action 1: Updating th delivery address of shipmet
             Action 2: Cancel a shipment
"""

import responses

from courier_client.client import FastShipClient
from courier_client.errors import CancellationNotAllowed


@responses.activate
def main() -> None:

    awb = "FS123456789"

    # updating the address
    responses.put(
        f"https://api.fastship.example/v1/shipments/{awb}/address",
        status=200,
    )

    # cancel a shipment
    responses.delete(
        f"https://api.fastship.example/v1/shipments/{awb}",
        status=204,
    )

    # cancel a shipment (conflict)
    responses.delete(
        f"https://api.fastship.example/v1/shipments/{awb}",
        status=409,
    )

    address = {
        "line1": "12 Anna Salai",
        "city": "Chennai",
        "pincode": "600002",
    }

    with FastShipClient(token="demo-token") as client:
        client.update_address(awb, address)
        print("Shipment address updated successfully")

        client.cancel(awb)
        print("True")

        try:
            client.cancel(awb)
        except CancellationNotAllowed as error:
            print(error)


if __name__ == "__main__":
    main()
