"""Generate a shipment receipt image and store it as a local POD artifact."""

from __future__ import annotations

import base64
import os
from dataclasses import dataclass
from enum import Enum
from pathlib import Path

from openai import OpenAI


class ShipmentState(str, Enum):
    IN_TRANSIT = "in_transit"
    DELIVERED = "delivered"
    EXCEPTION = "exception"


@dataclass(frozen=True)
class ShipmentEvent:
    shipment_id: str
    state: ShipmentState
    note: str


@dataclass(frozen=True)
class PodFile:
    shipment_id: str
    path: Path
    content_type: str = "image/png"


@dataclass(frozen=True)
class ReceiptRequest:
    shipment_id: str
    recipient: str
    delivered_at: str
    exception_note: str | None = None


class ReceiptService:
    def __init__(self, output_dir: Path, client: OpenAI | None = None) -> None:
        self.output_dir = output_dir
        self.client = client or self._client_from_environment()

    @staticmethod
    def _client_from_environment() -> OpenAI:
        return OpenAI(
            base_url="https://api.infrai.cc/v1",
            api_key=os.environ["INFRAI_API_KEY"],
        )

    def generate_pod(self, request: ReceiptRequest) -> tuple[ShipmentEvent, PodFile]:
        if not request.shipment_id or not request.recipient:
            raise ValueError("shipment_id and recipient are required")

        state = ShipmentState.EXCEPTION if request.exception_note else ShipmentState.DELIVERED
        note = request.exception_note or f"Delivered to {request.recipient} at {request.delivered_at}."
        prompt = (
            f"A clean logistics proof-of-delivery receipt for shipment {request.shipment_id}. "
            f"Recipient: {request.recipient}. Delivered at: {request.delivered_at}. "
            f"Status: {state.value}. Note: {note}."
        )
        result = self.client.images.generate(model="auto", prompt=prompt, response_format="b64_json")
        encoded = result.data[0].b64_json
        if not encoded:
            raise RuntimeError("image generation returned no image data")

        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / f"{request.shipment_id}-pod.png"
        path.write_bytes(base64.b64decode(encoded))
        return ShipmentEvent(request.shipment_id, state, note), PodFile(request.shipment_id, path)
