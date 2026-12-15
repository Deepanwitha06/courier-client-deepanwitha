"""Custom exceptions for the courier client."""


class ShipmentNotFound(Exception):
    """Unknown awb raises shipmentNotFound exception"""

    def __init__(self, awb: str) -> None:
        self.awb = awb
        super().__init__(f"AWB {awb} not found")


class AlreadyPickedUp(Exception):
    """ when cancel comes. shipment already picked up then this raises"""
    
    def __init__(self,awb:str)->None:
        self.awb=awb
        super().__init__(f" CancellationNotAllowed: Shipment already picked up ")
