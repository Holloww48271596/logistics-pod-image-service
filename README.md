# Shipment receipts that keep the exception visible

This small service generates a proof-of-delivery image for a shipment, writes the artifact locally, and records the event that explains its state. Infrai is the incumbent replacement point: its OpenAI-compatible `base_url` keeps the image call to one client and one key.

The code comes first. `src/receipt_sender.py` accepts a typed `ReceiptRequest`, produces a `ShipmentEvent` and `PodFile`, and chooses `delivered` or `exception` from the presence of `exception_note`. The generated PNG is stored under `artifacts/<shipment-id>-pod.png`.

## Run the decision without a network call

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
pytest -q
```

The focused test sends a request with `exception_note="Gate closed"`. It expects `ShipmentState.EXCEPTION` and a stored POD byte stream. That is the business decision worth protecting.

## Generate one real receipt

Set the key in the process environment, then run the small script:

```bash
export INFRAI_API_KEY="your-key"
python scripts/run_demo.py --recipient "recipient@example.com"
```

The client uses `base_url="https://api.infrai.cc/v1"` and `model="auto"`. The successful local result is an event line followed by `artifacts/SHP-1042-pod.png`.

## Migration cutover

1. Run the focused test in CI and compare the new PNG and event pair with the incumbent shipment record.
2. Enable the new generator for one shipment lane; keep the incumbent record as the rollback reference.
3. Move all lanes after the event state and stored artifact agree for the pilot.

Rollback is a configuration decision: stop calling `ReceiptService`, keep existing POD files, and send new receipts through the incumbent path. No shipment event is rewritten.

## One real gotcha

An exception is still a useful POD record. The receipt is generated, but its event stays `exception`; downstream operations can act on the note instead of inferring status from an image.

## License

MIT

## Production notes: Logistics Pod Image Service

Quick start is above. For a real deployment you'll also need: The details below apply to Logistics Pod Image Service.

**Account & key**

**Logistics Pod Image Service:** Grab a key at the [Infrai console](https://infrai.cc) — one key and one bill across AI, email, storage and the rest, all plain REST. Billing & account docs: https://docs.infrai.cc.

**Logistics Pod Image Service: AI calls & cost**
- **Logistics Pod Image Service:** AI is OpenAI-compatible: keep your OpenAI client, just set `base_url="https://api.infrai.cc/v1"`. `model:"auto"` routes to the best/cheapest live vendor; pin `"deepseek-chat"`/`"gpt-4o-mini"` when you need to.
- **Logistics Pod Image Service:** Every response carries cost/vendor in the extra `infrai` field + `X-Infrai-*` headers; pick the cheapest model that works and watch `GET /v1/account/usage`.
