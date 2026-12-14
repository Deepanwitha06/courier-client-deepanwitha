"""authenticated HTTP session client for the Fastship api"""

import os
from typing import Any

import requests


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
            raise ValueError("Fastship API is required")

        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update(
            {
                "Authorization": "Bearer {token}",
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
        method,
        path,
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


"""client=FastShipClient(token="my-token")
print(client.masked_authorization)
with FastShipClient.from_env() as client:
    print(client.masked_authorization)
    print(client.base_url)
    print(client.timeout)
client.close()"""

client = FastShipClient.from_env() 
print(client.session.headers['User-Agent']) 
print(client.session.headers['Authorization']) 
