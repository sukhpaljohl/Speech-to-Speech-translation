import asyncio
import io

from gtts import gTTS


class TTSService:
    def __init__(self):
        self._ready = True

    @property
    def ready(self) -> bool:
        return self._ready

    async def synthesize(self, text: str, lang: str = 'en', speed: float = 1.0) -> bytes:
        if not text.strip():
            return b''

        def _generate() -> bytes:
            buffer = io.BytesIO()
            tts = gTTS(text=text, lang=lang if len(lang) == 2 else 'en', slow=speed < 0.9)
            tts.write_to_fp(buffer)
            return buffer.getvalue()

        try:
            return await asyncio.to_thread(_generate)
        except Exception:
            return b''
