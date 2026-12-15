"""Authenticated HTTP session client for the FastShip API."""

import os
from datetime import date
from typing import Any

import requests

from courier_client.errors import ShipmentNotFound,AlreadyPickedUp
from courier_client.models import Shipment, ShipmentRequest, Tracking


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

    # just an alternative to create class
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

    """ Insterad of get_shipment, put_shipment etc we use request to define all the methods"""

    def request(
        self,
        method: str,
        path: str,
        *,
        timeout: tuple[float, float] | None = None,
        **kwargs: Any,
    ) -> requests.Response:
        url = f"{self.base_url}/{path.lstrip('/')}"

        response = self.session.request(
            method=method,
            url=url,
            timeout=timeout if timeout is not None else self.timeout,
            **kwargs,
        )
        return response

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

    """ MILESTONE 3: CREATE_SHIPMENT"""

    def create_shipment(
        self,
        request: ShipmentRequest,
        idempotency_key: str,
    ) -> Shipment:
        """Create a shipment using the courier API"""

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
            raise RuntimeError(f"Expected HTTP 201,received {response.status_code}")

        data = response.json()

        return Shipment(
            awb=data["awb"],
            status=data["status"],
            eta=date.fromisoformat(data["eta"]),
        )

    """ Milestone 4: Tracking """

    def track(self, awb: str) -> Tracking:
        """Retrieve tracking details for a shipment."""

        response = self.request("GET", f"/shipments/{awb}")
        if response.status_code == 404:
            raise ShipmentNotFound(awb)

        response.raise_for_status()
        data = response.json()
        events = data["events"]
        latest_event = events[-1]

        return Tracking(
            awb=data["awb"],
            status=data["status"],
            last_event=f"{latest_event['note']} at {latest_event['location']}",
        )


    """ Milestone 5: Update adress and cancel"""
    def update_address(self,awb:str,address:dict[str,str])->None:
        """Update the delivery address of shipment"""

        response=self.request(
            "PUT",
            f"/shipments/{awb}/address",
            json=address,
        )

        response.raise_for_status


    def cancel(self,awb:str)->None:
        """ Cancel a shipment"""

        response=self.request("DELETE",f"/shipments/{awb}")
        if response.status_code==409:
            raise AlreadyPickedUp(awb)

        response.raise_for_status()

"""  Mileston 2: practice input
client=FastShipClient(token="my-token")
print(client.masked_authorization)
with FastShipClient.from_env() as client:
    print(client.masked_authorization)
    print(client.base_url)
    print(client.timeout)
client.close()

 Milestone 2: sample input
client = FastShipClient.from_env() 
print(client.session.headers['User-Agent']) 
print(client.session.headers['Authorization'])

Milestone 3: sample input in m3_demo.py"""
