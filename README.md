# SurakshaSite

**Industrial Construction Site Safety Intelligence Digital Twin**

A research prototype that combines computer vision with simulated equipment telemetry to detect potential hazard events on construction sites.

> **Status:** Research prototype under development. Not a certified industrial safety system.

## Features

- YOLO-based person detection with OpenCV video processing
- Configurable polygon hazard zones with timestamped entry events
- Synthetic telemetry (temperature, pressure, gas concentration, vibration) and equipment state
- Rule-based, explainable context fusion of visual and telemetry data
- FastAPI backend and Streamlit monitoring dashboard

## Demo

![SurakshaSite simulated dashboard demo](docs/demo_dashboard.gif)

> The GIF is a **simulated** walkthrough: the scene, worker motion and telemetry are synthetic and person boxes are scripted. The zone check and fusion decisions are produced by this repo's real code (`point_in_polygon`, `classify_context`). Regenerate it with `python -m scripts.make_demo_gif`.

## Architecture

```mermaid
flowchart LR
    A["Video input"] --> B["YOLO person<br/>detection"]
    B --> C["Zone<br/>monitoring"]
    C --> D["Vision event<br/>log"]
    D --> G["Context<br/>fusion"]
    E["Synthetic<br/>telemetry"] --> G
    F["Equipment<br/>state"] --> G
    G --> H["Safety event<br/>API"]
    H --> I["Streamlit<br/>dashboard"]
```

## Tech Stack

Python, YOLO, OpenCV, NumPy, Pandas, FastAPI, Pydantic, Streamlit, Plotly, Pytest

## Quick Start

```bash
git clone https://github.com/jiya2401/SurakshaSite.git
cd SurakshaSite
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m scripts.generate_demo_data
pytest -q
```

Run the backend (docs at `http://127.0.0.1:8000/docs`):

```bash
uvicorn backend.api:app --reload
```

Run the dashboard in a second terminal:

```bash
streamlit run frontend/dashboard.py
```

Run video-based zone monitoring (YOLO weights download on first use):

```bash
python -m src.safety_twin.vision.zone_monitor --video "path/to/your_video.mp4" --machine-state ACTIVE
```

## Research Question

Does combining video-based worker-zone observations with equipment-state and telemetry context improve potential hazard-event identification compared with vision-only or telemetry-only approaches?

Planned metrics: precision, recall, F1-score, false alerts per minute, event processing latency, and inference FPS.

## Limitations

- Telemetry is synthetic, not real sensor data.
- Hazard zones are 2D image-space regions, not physical 3D boundaries.
- Person detection does not establish PPE compliance or unsafe behavior.
- Not validated at a real construction site; thresholds are not certified safety limits.
- Must not replace trained safety personnel or certified safety equipment.

See [docs/PROJECT_SCOPE.md](docs/PROJECT_SCOPE.md) for the evidence boundary and evaluation design. 