"""Custom exceptions for the courier client."""


class ShipmentNotFound(Exception):
    """Unknown awb raises shipmentNotFound exception"""

    def __init__(self, awb: str) -> None:
        self.awb = awb
        super().__init__(f"AWB {awb} not found")
