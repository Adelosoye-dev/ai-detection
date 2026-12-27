# AI Detection

Detects guns in images, videos and live RTSP camera or drone feeds, using a YOLOv8 model behind a FastAPI server.

> **Status:** demo. The model can miss guns and raise false alarms, so do not rely on it for safety decisions.

## Features

- Analyze uploaded images and videos
- Monitor RTSP streams, with live preview, alert snapshots and recordings
- Interactive API documentation (Swagger)
- Simple web page for testing

The included model (`models/best.pt`) has one label, `Gun`. It does not detect fire.

## Setup (Windows, Python 3.11)

```powershell
git clone https://github.com/Adelosoye-dev/ai-detection.git
cd ai-detection
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Run

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

- Swagger: http://localhost:8000/docs
- Test page: http://localhost:8000/ui

## Main endpoints

| Method | Path | Purpose |
|---|---|---|
| POST | `/analyze-image` | Analyze an image |
| POST | `/analyze-video` | Analyze a video |
| POST | `/streams/start` | Start monitoring an RTSP stream |
| POST | `/streams/stop` | Stop a stream |
| GET | `/streams/status` | List streams |
| GET | `/streams/{stream_id}/preview` | Watch a stream with detections marked |
| GET | `/streams/recordings` | List recordings |

## Configuration

All settings are optional. To change one, set an environment variable or add it to a `.env` file in the project folder. Do not commit `.env`.

| Variable | Default | Purpose |
|---|---|---|
| `WEAPON_DETECT_MODEL_PATH` | `models/best.pt` | Model file |
| `WEAPON_DETECT_CONF_THRESHOLD` | `0.25` | Minimum confidence to report a detection |
| `WEAPON_DETECT_ALERT_CONF_THRESHOLD` | `0.3` | Minimum confidence to raise an alert |
| `WEAPON_DETECT_FRAME_SKIP` | `5` | Analyze every Nth frame of a video |
| `WEAPON_DETECT_STREAM_INFERENCE_FPS` | `10` | Target detection rate for streams |
| `WEAPON_DETECT_MAX_STREAMS` | `10` | Maximum number of streams |
| `WEAPON_DETECT_ENABLE_STREAM_RECORDING` | `true` | Record streams to disk |

See `app/core/config.py` for the full list.

## Security

The API has no login, and `/streams/status` shows full RTSP addresses, including any passwords in them. Add authentication before making the server reachable by others.

## Credits

Original project by [fktona](https://github.com/fktona) and [Olajumoke](https://github.com/Adelosoye-dev).
