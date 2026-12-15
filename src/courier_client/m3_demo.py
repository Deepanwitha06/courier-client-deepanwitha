from decimal import Decimal
from unittest.mock import Mock, patch

from courier_client.client import FastShipClient
from courier_client.models import ShipmentRequest

request = ShipmentRequest(
    order_id="ORD-1001",
    consignee="Asha",
    phone="9876543210",
    pincode="600001",
    weight_g=750,
    cod_amount=Decimal("499.00"),
)

mock_response = Mock()
mock_response.status_code = 201
mock_response.json.return_value = {
    "awb": "FS123456789",
    "status": "CREATED",
    "eta": "2026-11-26",
}

with (
    FastShipClient(token="demo-token") as client,
    patch.object(
        client,
        "request",
        return_value=mock_response,
    ) as mocked_request,
):

    shipment = client.create_shipment(
        request,
        idempotency_key="ORD-1001-v1",
    )

    print(shipment)
    print(type(shipment.eta))

    mocked_request.assert_called_once()
    print(mocked_request.call_args)
