import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.receipt_sender import ReceiptRequest, ReceiptService


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--recipient", required=True)
    args = parser.parse_args()

    event, pod = ReceiptService(Path("artifacts")).generate_pod(
        ReceiptRequest(
            shipment_id="SHP-1042",
            recipient=args.recipient,
            delivered_at="2026-10-24T10:15:00Z",
        )
    )
    print(event.state.value, pod.path)


if __name__ == "__main__":
    main()
