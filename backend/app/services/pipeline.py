import asyncio
from dataclasses import dataclass
from typing import AsyncIterator, Callable, Optional

from backend.app.models.schemas import TranscriptMessage, TranslationConfig
from backend.app.services.output_routing import OutputRoutingService
from backend.app.services.stt import STTService
from backend.app.services.translation import TranslationService
from backend.app.services.tts import TTSService


@dataclass
class PipelineServices:
    stt: STTService
    translation: TranslationService
    tts: TTSService
    output: OutputRoutingService


class RealtimePipeline:
    def __init__(self, services: PipelineServices):
        self.services = services
        self.running = False

    async def run(
        self,
        audio_stream: AsyncIterator[bytes],
        config: TranslationConfig,
        on_update: Callable[[TranscriptMessage], asyncio.Future],
    ) -> None:
        self.running = True
        async for chunk in audio_stream:
            if not self.running:
                break

            partial_text, detected = await self.services.stt.transcribe(chunk, config.source_language)
            if not partial_text:
                continue

            translated = await self.services.translation.translate(
                partial_text,
                source=detected or config.source_language,
                target=config.target_language,
            )

            msg = TranscriptMessage(
                partial_text=partial_text,
                final_text=partial_text,
                translated_text=translated,
                detected_language=detected,
            )
            await on_update(msg)

            tts_audio = await self.services.tts.synthesize(
                translated,
                lang=config.target_language,
                speed=config.speed,
            )
            await self.services.output.play(tts_audio, config.virtual_mic_enabled)

    def stop(self) -> None:
        self.running = False
