"""Command-line interface for the courier client."""

import argparse
import logging
import sys

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s - %(message)s",
)

from courier_client.client import FastShipClient
from courier_client.errors import CourierError


def create_parser() -> argparse.ArgumentParser:
    """Create the command-line argument parser."""

    parser = argparse.ArgumentParser(
        prog="courier",
        description="FastShip Courier Command Line Tool",
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True,
    )

    # Track command
    track_parser = subparsers.add_parser(
        "track",
        help="Track a shipment",
    )
    track_parser.add_argument("awb", help="Shipment AWB number")

    # Cancel command
    cancel_parser = subparsers.add_parser(
        "cancel",
        help="Cancel a shipment",
    )
    cancel_parser.add_argument("awb", help="Shipment AWB number")

    # List command
    list_parser = subparsers.add_parser(
        "list",
        help="List shipments",
    )
    list_parser.add_argument(
        "--status",
        help="Filter shipments by status",
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    """Run the courier command-line application."""

    parser = create_parser()
    args = parser.parse_args(argv)

    try:
        with FastShipClient.from_env() as client:

            if args.command == "track":
                tracking = client.track(args.awb)

                print(f"{tracking.awb} " f"{tracking.status} " f"{tracking.last_event}")

            elif args.command == "cancel":
                client.cancel(args.awb)
                print(f"Shipment {args.awb} cancelled successfully.")

            elif args.command == "list":
                for shipment in client.iter_shipments(status=args.status):
                    print(f"{shipment.awb} " f"{shipment.status} " f"{shipment.eta}")

        return 0

    except CourierError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
