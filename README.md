# AI Detection

Detects guns, fire and smoke in images, videos and live RTSP camera or drone feeds, using YOLOv8 models behind a FastAPI server.

> **Status:** demo. The model can miss guns or fires and raise false alarms, so do not rely on it for safety decisions.

## Features

- Analyze uploaded images and videos
- Monitor RTSP streams, with live preview, alert snapshots and recordings
- Interactive API documentation (Swagger)
- Simple web page for testing

Two models run on every image: `models/best.pt` (guns) and `models/fire_smoke.pt` (fire and smoke).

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
- Live video: http://localhost:8000/live

## Live video

Open `/live`, then start the webcam or paste an RTSP address from a drone, phone or network camera and click **Connect**. The app reconnects by itself if the feed drops. For a drone that only offers RTMP, send it to a media server such as MediaMTX and use the server's RTSP address.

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

All settings are optional. To change one, set an environment variable or copy `.env.example` to `.env` and edit it. Do not commit `.env`.

| Variable | Default | Purpose |
|---|---|---|
| `WEAPON_DETECT_MODEL_PATH` | `models/best.pt` | Model file |
| `WEAPON_DETECT_ENABLE_FIRE_DETECTION` | `true` | Run the fire and smoke model |
| `WEAPON_DETECT_ENABLE_LIVE_MONITORING` | `true` | Screen, webcam and RTSP features |
| `WEAPON_DETECT_ENABLE_GALLERY` | `true` | Results gallery on the test page |
| `WEAPON_DETECT_MAX_UPLOAD_MB` | `0` | Upload size limit (0 = unlimited) |
| `WEAPON_DETECT_CONF_THRESHOLD` | `0.25` | Minimum confidence to report a detection |
| `WEAPON_DETECT_ALERT_CONF_THRESHOLD` | `0.3` | Minimum confidence to raise an alert |
| `WEAPON_DETECT_FRAME_SKIP` | `5` | Analyze every Nth frame of a video |
| `WEAPON_DETECT_STREAM_INFERENCE_FPS` | `10` | Target detection rate for streams |
| `WEAPON_DETECT_MAX_STREAMS` | `10` | Maximum number of streams |
| `WEAPON_DETECT_ENABLE_STREAM_RECORDING` | `true` | Record streams to disk |

See `app/core/config.py` for the full list.

## Hosting

The `Dockerfile` runs an upload-only server: live monitoring and the gallery are off, and uploads are limited to 50 MB. It peaks at just under 512 MB of memory with one user at a time, so allow 2 GB for heavier use.

`render.yaml` sets this up on Render's free plan, where images take around 10 seconds and videos can take minutes:
https://render.com/deploy?repo=https://github.com/Adelosoye-dev/ai-detection

## Security

The API has no login, and `/streams/status` shows full RTSP addresses, including any passwords in them. Add authentication before making the server reachable by others.

## Credits

- Original project by [fktona](https://github.com/fktona) and [Olajumoke](https://github.com/Adelosoye-dev)
- Gun model: [Subh775/Firearm_Detection_Yolov8n](https://huggingface.co/Subh775/Firearm_Detection_Yolov8n) (AGPL-3.0)
- Fire and smoke model: [rabahdev/fire-smoke-yolov8n](https://huggingface.co/rabahdev/fire-smoke-yolov8n) (AGPL-3.0)
- Detection library: [Ultralytics](https://github.com/ultralytics/ultralytics) (AGPL-3.0)
