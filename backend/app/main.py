import asyncio
import base64
from pathlib import Path

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend.app.core.config import get_settings
from backend.app.models.schemas import HealthStatus, TranscriptMessage, TranslationConfig
from backend.app.services.audio_capture import AudioCaptureService, MobileAudioBuffer
from backend.app.services.output_routing import OutputRoutingService
from backend.app.services.pipeline import PipelineServices, RealtimePipeline
from backend.app.services.stt import STTService
from backend.app.services.translation import TranslationService
from backend.app.services.tts import TTSService

settings = get_settings()
app = FastAPI(title=settings.app_name)
app.add_middleware(CORSMiddleware, allow_origins=['*'], allow_methods=['*'], allow_headers=['*'])

frontend_dir = Path(__file__).resolve().parents[2] / 'frontend'
app.mount('/static', StaticFiles(directory=frontend_dir), name='static')

stt = STTService(settings.stt_model)
translation = TranslationService(settings.mode)
tts = TTSService()
output = OutputRoutingService()
mobile_buffer = MobileAudioBuffer()
audio_capture = AudioCaptureService()
pipeline = RealtimePipeline(PipelineServices(stt=stt, translation=translation, tts=tts, output=output))


@app.get('/')
async def index():
    return FileResponse(frontend_dir / 'index.html')


@app.get('/mobile')
async def mobile_page():
    return FileResponse(frontend_dir / 'mobile.html')


@app.get('/health', response_model=HealthStatus)
async def health() -> HealthStatus:
    return HealthStatus(
        status='ok',
        stt_ready=stt.ready,
        tts_ready=tts.ready,
        translation_ready=translation.ready,
    )


@app.websocket('/ws/mobile-audio')
async def mobile_audio_socket(ws: WebSocket):
    await ws.accept()
    try:
        while True:
            data = await ws.receive_bytes()
            await mobile_buffer.push(data)
    except WebSocketDisconnect:
        return


@app.websocket('/ws/realtime')
async def realtime_socket(ws: WebSocket):
    await ws.accept()
    task = None

    async def publish(msg: TranscriptMessage):
        payload = msg.model_dump()
        await ws.send_json({'type': 'update', 'data': payload})

    try:
        while True:
            event = await ws.receive_json()
            etype = event.get('type')

            if etype == 'start':
                cfg = TranslationConfig(**event.get('config', {}))
                source = cfg.input_source
                stream = mobile_buffer.stream() if source == 'mobile' else audio_capture.capture(source)
                task = asyncio.create_task(pipeline.run(stream, cfg, publish))
                await ws.send_json({'type': 'status', 'message': 'pipeline_started'})

            elif etype == 'stop':
                pipeline.stop()
                if task:
                    task.cancel()
                await ws.send_json({'type': 'status', 'message': 'pipeline_stopped'})

            elif etype == 'tts_preview':
                text = event.get('text', '')
                lang = event.get('lang', 'en')
                audio = await tts.synthesize(text, lang)
                await ws.send_json({'type': 'tts_preview', 'audio_b64': base64.b64encode(audio).decode('utf-8')})

    except WebSocketDisconnect:
        pipeline.stop()
        if task:
            task.cancel()
