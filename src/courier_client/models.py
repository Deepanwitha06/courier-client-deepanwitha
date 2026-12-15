from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass
class ShipmentRequest:
    """Details required to create a shipment"""

    order_id: str
    consignee: str
    phone: str
    pincode: str
    weight_g: int
    cod_amount: Decimal


@dataclass
class Shipment:
    """Shipment details returned by the courier API"""

    awb: str
    status: str
    eta: date


@dataclass
class Tracking:
    """Tracking details will be returned"""

    awb: str
    status: str
    last_event: str
