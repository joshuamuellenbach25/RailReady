# RailReady

A rail foreman can photograph a damaged tie, record a voice note and mark the location without a signal. When the phone reconnects, the office can review the evidence, price the repair and send a proposal. A person checks each AI finding before it goes into an estimate.

[Watch the two-minute demo](#demo) · [Image evaluation](#image-evaluation) · [Field test](https://joshuamuellenbach.com/projects/railready) · [Run locally](#running-locally)

## How a photo becomes a work order

One field photo, from the phone to the accepted job. Routes are the real API paths in `backend/`.

```mermaid
%%{init: {"sequence": {"noteMargin": 18, "boxMargin": 12, "actorMargin": 70, "messageMargin": 40, "width": 170}}}%%
sequenceDiagram
    participant F as Foreman<br/>(Expo app)
    participant API as FastAPI<br/>backend
    participant AI as Photo<br/>analysis job
    participant O as Office<br/>(web app)
    participant C as Customer<br/>(proposal link)
    participant DB as MongoDB

    Note over F: Offline: photo saved<br/>to SQLite with its<br/>SHA-256, queued<br/>in the outbox
    F->>API: POST /visits/{id}/evidence, PUT content
    F->>API: POST /evidence/{id}/verify
    API->>API: server hash = phone hash?<br/>Verified : Hash mismatch
    API->>AI: enqueue analysis (verified photos only)
    AI->>DB: findings saved as candidates, never as facts
    O->>API: POST /candidates/{id}/decision
    Note over O,API: A person confirms, corrects or dismisses<br/>every finding before it can be priced
    O->>API: scope items, lines, POST /engagements/{id}/publish
    API->>DB: frozen, immutable proposal version
    O->>API: POST /versions/{id}/share<br/>(link stores only a token hash)
    C->>API: POST /proposals/{token}/accept
    API->>DB: compare-and-swap: accept only<br/>if no version is accepted yet
    API->>DB: work order insert-if-absent<br/>plus unique index
    API-->>C: accepted, exactly one work order
```

## My contribution

Karthik Reddy Pagilla and I built RailReady for the construction track at VibeCon 2026. I field-tested the map and capture screen in San Francisco and wrote our pitch. After the event, I [added map-based inspections, work orders, invoices and handoff checklists](https://github.com/joshuamuellenbach25/RailReady/commit/c35682e6c48813e25b946568ffb2b3e0244c3d46) and open-sourced the project.

## How the image review works

1. **Find possible damage.** The [photo pipeline](backend/photo_pipeline.py) locates track components and examines each one in the context of the whole photo.
2. **Keep findings tied to the photo.** The [3D processor](backend/photo_scene_processor.py) runs Depth Anything V2 Small with ONNX Runtime to estimate relative depth from one photo. It builds a 3D scene from colored points called Gaussian splats. A reviewer can trace a marker back to the original photo.
3. **Ask for a decision.** The [review screen](frontend/src/components/rr/CandidateCard.jsx) lets the reviewer confirm, correct or dismiss a suggestion. The [API](backend/routes_ai.py) records the decision.

## Image evaluation

How often does the model flag a tie when the instructions change? The [image analysis code](backend/ai_image.py) ran two prompts on the same 20 U.S. track images. The comparison uses a reconstruction of the earlier prompt.

| On the same 20 images | Reconstructed v1.2 | v1.3.1 |
| --- | ---: | ---: |
| Images flagged for tie deterioration | 14 | 3 |
| Images flagged for a missing or displaced fastener | 13 | 7 |
| Images the model could not assess | 4 | 7 |
| Median time per image | 9.4 s | 8.2 s |

With the revised prompt, the model raised fewer flags and declined to assess more images. Human reviewers still need to check which flags were justified and which defects the model missed. One case worth checking is [wc028](eval/tie_fastener/originals/wc028.jpg), where the earlier prompt flagged a fastener and the revised prompt did not.

[Evaluation report](eval/tie_fastener/REPORT.md) · [Saved outputs](eval/tie_fastener/results) · [Review sheet](eval/tie_fastener/review_sheet.csv) · [Image credits](eval/tie_fastener/manifest.csv)

The current review sheet has 37 images, including these 20. The report preserves earlier results for five additional overhead images that have since been archived.

## Demo

https://github.com/user-attachments/assets/731de5a8-39ba-4ec7-b6db-169aa5bf274d

The demo covers the pitch, field capture and office review. [Open the MP4](docs/media/railready-demo.mp4).

<img src="docs/media/field-test.jpg" width="420" alt="Field test at mile marker 3, documented in the app">

Field test at mile marker 3, documented in the app.

| Field capture on the phone | Departure check before leaving the site |
| --- | --- |
| <img src="docs/media/phone-capture.jpg" width="300" alt="Phone app capture screen with photo, video, voice note, measurement and location buttons"> | <img src="docs/media/phone-departure-check.jpg" width="300" alt="Departure check asking where the work is, with an answer field"> |

**Office review.** The model marks a possible damaged tie and a rail joint on the photo. Each finding waits as "Does this look right?" until a person confirms it. Details from voice notes fill the checklist.

![Office review screen with photo markers, pending findings and checklist values from voice notes](docs/media/web-review.jpg)

**Inspection summary.** Photos, the voice note transcript, open questions and an urgent safety warning on one page.

![Inspection page with photos, voice note, transcript, open questions, checklist and an urgent safety warning](docs/media/web-inspection.jpg)

## What it does

- **Offline field capture.** Expo app with a local SQLite store, SHA-256 hashed evidence and an outbox that syncs with backoff.
- **Photo and voice analysis.** Image findings and speech-to-text extraction come back as candidates. A person confirms every one before it reaches an estimate.
- **Interactive 3D view per photo.** Depth Anything V2 Small (ONNX, pinned and hash-verified) turns a single photo into a Gaussian-splat scene in the browser, with finding markers linked to the original image.
- **Estimating and proposals.** Decimal money math, frozen agreement packets, immutable versions, and public proposal links that store only a token hash.
- **Accept to work order.** Compare-and-swap writes plus unique indexes guarantee one accepted proposal yields one work order.
- **Map-first inspections.** Start an inspection from a pin on a rail-only map (public GTFS, NTAD and Caltrans data), by GPS, coordinates or a verified milepost.
- **Repairs, paperwork and invoicing.** Office-started repairs with PO references, generated work-order, invoice and packet PDFs, contract progress packets and an optional invoice email channel.
- **Video capture and review**, plus a step guide (Capture, Review, Details) and handoff checklists that block submission until required items are answered.
- **Role scoping.** JWT auth. Foremen, estimators and customers each see only their own routes and data.

## Stack

| Part | Technology |
| --- | --- |
| API | Python, FastAPI, MongoDB |
| Web app | React 19, Tailwind, PlayCanvas SuperSplat viewer |
| Field app | Expo 58, React Native, expo-router, expo-sqlite |
| Models | Depth Anything V2 Small (ONNX), LLM image and text adapters, Whisper transcription |

## Layout

```
backend/    FastAPI service, domain modules, seed data, tests
frontend/   Web workspace (office, estimating, 3D scene, proposals)
mobile/     Expo field app
eval/       Tie and fastener image evaluation set (openly licensed images, manifest, results)
docs/spec/  Product requirements and user journeys, by build phase
```

## Running locally

1. Start MongoDB. In `backend/`, `frontend/` and `mobile/`, copy `env.example` to `.env` and fill it in. The seed script and the tests read the demo account password from `SEED_PASSWORD`.
2. Install the API dependencies (Python 3.11). `emergentintegrations` comes from Emergent's package index, and `llama_cpp_python` is only needed for the optional local text model:
   ```
   cd backend
   grep -vE '^(emergentintegrations|llama_cpp_python)' requirements.txt > /tmp/req.txt
   pip install -r /tmp/req.txt
   pip install --no-deps emergentintegrations==0.2.2 --extra-index-url https://d33sy5i8bnduwe.cloudfront.net/simple/
   uvicorn server:app --port 8001
   ```
3. `cd frontend && yarn install && yarn start`
4. `cd mobile && yarn install && yarn start`
5. Tests: with the API running, `cd backend && pytest api_tests`.

AI features need `EMERGENT_LLM_KEY` (or your own adapter) and `RAILREADY_DEPTH_MODEL_PATH` pointing to the downloaded depth model. The app was built on the Emergent platform, and some integrations route through its proxy by default.

## Team

[Joshua Muellenbach](https://joshuamuellenbach.com/projects/railready) and Karthik Reddy Pagilla.

## License

MIT. See `LICENSE`.

## Credits

- Depth Anything V2 Small, Apache-2.0: https://huggingface.co/depth-anything/Depth-Anything-V2-Small
- SuperSplat viewer: https://github.com/playcanvas/supersplat-viewer
- Evaluation images are Wikimedia Commons files under CC0, PD, CC BY or CC BY-SA. Authors and licenses are listed per row in `eval/tie_fastener/manifest.csv`.
- The blank work-order layout in `backend/form_templates/` comes from a free public Smartsheet template; source and disclaimer are in `generic_repair_work_order_v1.json`. It is not covered by this repo's MIT license.
