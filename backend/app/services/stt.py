import asyncio
import tempfile
from typing import Tuple

from langdetect import detect

try:
    from faster_whisper import WhisperModel
except Exception:  # optional dependency/runtime fallback
    WhisperModel = None


class STTService:
    def __init__(self, model_size: str = 'base'):
        self.model = None
        self._ready = False
        if WhisperModel:
            try:
                self.model = WhisperModel(model_size, device='auto', compute_type='int8')
                self._ready = True
            except Exception:
                self.model = None

    @property
    def ready(self) -> bool:
        return self._ready

    async def transcribe(self, pcm_chunk: bytes, source_language: str = 'auto') -> Tuple[str, str]:
        if not pcm_chunk:
            return '', ''

        if self.model:
            with tempfile.NamedTemporaryFile(suffix='.wav') as f:
                import wave

                with wave.open(f.name, 'wb') as wav:
                    wav.setnchannels(1)
                    wav.setsampwidth(2)
                    wav.setframerate(16000)
                    wav.writeframes(pcm_chunk)
                segments, info = await asyncio.to_thread(
                    self.model.transcribe,
                    f.name,
                    language=None if source_language == 'auto' else source_language,
                    vad_filter=True,
                )
                text = ''.join(seg.text for seg in segments).strip()
                detected = info.language or ''
                return text, detected

        # graceful fallback to keep app functional without model download
        fake = f'[audio {len(pcm_chunk)} bytes]'
        return fake, 'unknown'

    def detect_language(self, text: str) -> str:
        if not text.strip():
            return ''
        try:
            return detect(text)
        except Exception:
            return ''
