from pathlib import Path

from src.receipt_sender import ReceiptRequest, ReceiptService, ShipmentState


class FakeImages:
    def generate(self, **kwargs):
        class Image:
            b64_json = "aGVsbG8="

        class Result:
            data = [Image()]

        return Result()


class FakeClient:
    images = FakeImages()


def test_exception_note_keeps_pod_event_in_exception_state(tmp_path: Path) -> None:
    event, pod = ReceiptService(tmp_path, FakeClient()).generate_pod(
        ReceiptRequest("SHP-1042", "Mina Chen", "2026-10-24T10:15:00Z", "Gate closed")
    )

    assert event.state is ShipmentState.EXCEPTION
    assert event.note == "Gate closed"
    assert pod.path.read_bytes() == b"hello"
