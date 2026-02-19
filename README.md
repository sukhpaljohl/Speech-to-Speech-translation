# Real-Time Speech-to-Speech Translation System

Production-style, modular starter for low-latency speech-to-speech translation with desktop/system capture, mobile audio streaming, translation, TTS, and virtual microphone routing.

## Folder Structure

```text
.
├── backend/
│   └── app/
│       ├── core/config.py
│       ├── main.py
│       ├── models/schemas.py
│       └── services/
│           ├── audio_capture.py
│           ├── output_routing.py
│           ├── pipeline.py
│           ├── stt.py
│           ├── translation.py
│           └── tts.py
├── frontend/
│   ├── app.js
│   ├── index.html
│   ├── mobile.html
│   └── styles.css
├── .env.example
└── requirements.txt
```

## Architecture Diagram

```mermaid
flowchart LR
    A[Desktop Input\nSystem Audio/Mic] --> B[FFmpeg Capture Layer]
    M[Mobile Web Mic\nWebSocket Stream] --> C[Mobile Buffer]
    B --> D[Streaming STT\nFaster-Whisper]
    C --> D
    D --> E[Translation Engine\nLocal/Cloud]
    E --> F[TTS Engine\ngTTS/Provider]
    F --> G[Output Router]
    G --> H[Speakers]
    G --> I[Virtual Mic\nVB-Cable/BlackHole/Pulse Sink]
    D --> J[Live Transcript Panel]
    E --> K[Live Translation Panel]
```

## Tech Stack & Justification

- **FastAPI + WebSocket**: low-overhead bi-directional streaming for UI and mobile audio.
- **FFmpeg**: reliable cross-platform audio ingest + device routing glue.
- **Faster-Whisper**: strong latency/quality tradeoff for streaming STT with GPU support.
- **gTTS (swap-ready)**: simple baseline neural-like TTS interface with provider abstraction point.
- **Web UI**: fast iteration for desktop controls + mobile browser streaming without native mobile app.

## Features Implemented

- Desktop input source selection: `system`, `microphone`, `mobile`.
- Mobile web page (`/mobile`) streams mic audio to backend WebSocket.
- Real-time STT -> translation -> TTS async pipeline.
- Live transcript + translation panels in UI.
- Virtual microphone routing command paths for:
  - Windows: VB-Cable
  - macOS: BlackHole
  - Linux: Pulse virtual sink
- Configurable local/cloud translation mode.
- Push-to-talk / always-on flags in config surface (ready for policy wiring).

## Installation

### 1) Clone and create environment

```bash
git clone <repo-url>
cd Speech-to-Speech-translation
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

### 2) Install platform audio dependencies

#### Windows
1. Install [FFmpeg](https://ffmpeg.org/download.html) and add to PATH.
2. Install **VB-Cable**.
3. Install optional **virtual-audio-capturer** (or use WASAPI loopback via ffmpeg input tuning).

#### macOS
1. `brew install ffmpeg`
2. Install **BlackHole 2ch**.
3. In Audio MIDI Setup, create aggregate/multi-output if needed.

#### Linux (Pulse/PipeWire)
1. `sudo apt install ffmpeg pulseaudio-utils`
2. Create virtual sink:
   ```bash
   pactl load-module module-null-sink sink_name=VirtualMic sink_properties=device.description=VirtualMic
   pactl load-module module-remap-source master=VirtualMic.monitor source_name=VirtualMicSource source_properties=device.description=VirtualMicSource
   ```

### 3) Start server

```bash
uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --reload
```

Open desktop UI: `http://localhost:8000/`

Open mobile sender: `http://<desktop-lan-ip>:8000/mobile`

## Discord / Zoom / OBS Routing

1. Enable **Virtual Mic** toggle in app UI.
2. Start pipeline.
3. In Discord Voice settings:
   - Input Device: `CABLE Output` (Windows) / `BlackHole` (macOS) / `VirtualMicSource` (Linux)
   - Output Device: your speakers/headphones
4. Speak/play source audio; translated speech is fed to virtual input.

## Step-by-step Implementation Plan

1. Capture audio using FFmpeg backend (WASAPI/avfoundation/pulse).
2. Chunk and stream PCM frames asynchronously.
3. Run streaming STT (partial/final text).
4. Translate each finalized phrase with local/cloud translator.
5. Synthesize translated text via low-latency TTS.
6. Route TTS output to physical speaker + virtual mic.
7. Expose controls and live text panes in WebSocket UI.
8. Add observability (latency metrics), retry/backpressure, and model warm-up.

## Latency Optimization (<2s target)

- Keep chunks at ~250–500 ms and overlap with VAD.
- Use GPU (`faster-whisper` int8/float16) when available.
- Warm models on startup with short dummy inference.
- Run STT, translation, and TTS in pipelined async tasks with bounded queues.
- Use streaming-capable cloud APIs for translation/TTS when scaling.
- Avoid transcoding hops (use PCM where possible).
- Keep network local for mobile audio (LAN WebSocket/WebRTC).

## Stretch Goals Roadmap

- Voice cloning adapter (e.g., XTTS / ElevenLabs voice clone profiles).
- Speaker diarization (pyannote).
- RNNoise/DeepFilterNet suppression.
- AEC for duplex calls.
- Fully offline mode with local NMT + local neural TTS.

## Example Configuration

`.env.example` already includes:

- Local/cloud mode
- Source/target language
- Voice/speed/pitch
- Virtual mic toggle
- Push-to-talk vs always-on flags

