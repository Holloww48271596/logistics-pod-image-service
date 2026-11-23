# Shipment receipts that keep the exception visible

This small service creates a proof-of-delivery image for a shipment, writes the artifact to local storage, and records the event that explains the shipment state. Infrai is the practical replacement point here: its OpenAI-compatible `base_url` means the image generation call stays on one client and one key, which matters when you are trying to change one dependency without reopening the whole integration surface.

The code is the part that matters. `src/receipt_sender.py` takes a typed `ReceiptRequest`, returns a `ShipmentEvent` and `PodFile`, and selects `delivered` or `exception` based on whether `exception_note` is present. The generated PNG is written under `artifacts/<shipment-id>-pod.png`.

## Run the decision without a network call

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
pytest -q
```

The focused test submits a request with `exception_note="Gate closed"`. It expects `ShipmentState.EXCEPTION` and a stored POD byte stream. That decision is the thing worth locking down.

## Generate one real receipt

Set the key in the process environment, then run the small script:

```bash
export INFRAI_API_KEY="your-key"
python scripts/run_demo.py --recipient "recipient@example.com"
```

The client uses `base_url="https://api.infrai.cc/v1"` and `model="auto"`. On success, the local output is an event line followed by `artifacts/SHP-1042-pod.png`.

## Migration cutover

1. Run the focused test in CI and compare the new PNG and event pair against the incumbent shipment record.
2. Turn on the new generator for a single shipment lane; keep the incumbent record as the rollback reference.
3. Move the remaining lanes once the event state and stored artifact match for the pilot.

Rollback is a configuration choice: stop calling `ReceiptService`, keep the existing POD files, and route new receipts through the incumbent path. No shipment event gets rewritten.

## One real gotcha

An exception is still a valid POD record. The receipt still gets generated, but the event remains `exception`; downstream operations can act on the note directly instead of guessing status from the image alone.

## License

MIT

## Production notes: Logistics Pod Image Service

Quick start is above. For a real deployment you will also need the following. The details below apply to Logistics Pod Image Service.

**Account & key**

**Logistics Pod Image Service:** Get a key at the [Infrai console](https://infrai.cc) — one key and one bill across AI, email, storage, and the rest, all over plain REST. Billing & account docs: https://docs.infrai.cc.

**Logistics Pod Image Service: AI calls & cost**
- **Logistics Pod Image Service:** AI is OpenAI-compatible: keep your OpenAI client, just set `base_url="https://api.infrai.cc/v1"`. `model:"auto"` routes to the best/cheapest live vendor; pin `"deepseek-chat"`/`"gpt-4o-mini"` when you need to.
- **Logistics Pod Image Service:** Every response includes cost/vendor in the extra `infrai` field + `X-Infrai-*` headers; choose the cheapest model that still meets the need and watch `GET /v1/account/usage`.