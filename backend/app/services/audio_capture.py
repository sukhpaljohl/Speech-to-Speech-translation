import asyncio
import os
import shlex
from typing import AsyncIterator


class AudioCaptureService:
    """Cross-platform input capture wrapper using FFmpeg.

    Emits raw PCM 16-bit mono chunks @16kHz.
    """

    def __init__(self, sample_rate: int = 16000, chunk_seconds: float = 0.5):
        self.sample_rate = sample_rate
        self.chunk_bytes = int(sample_rate * chunk_seconds * 2)

    def _ffmpeg_source(self, source: str) -> str:
        platform = os.uname().sysname.lower()
        if platform.startswith('linux'):
            if source == 'system':
                return '-f pulse -i default'
            return '-f pulse -i default'
        if platform.startswith('darwin'):
            device = 'BlackHole 2ch' if source == 'system' else ':0'
            return f'-f avfoundation -i "{device}"'
        # windows fallback
        if source == 'system':
            return '-f dshow -i audio="virtual-audio-capturer"'
        return '-f dshow -i audio="Microphone (Default)"'

    async def capture(self, source: str = 'system') -> AsyncIterator[bytes]:
        source_args = self._ffmpeg_source(source)
        cmd = (
            f'ffmpeg -loglevel warning {source_args} '
            f'-ac 1 -ar {self.sample_rate} -f s16le pipe:1'
        )
        proc = await asyncio.create_subprocess_exec(
            *shlex.split(cmd),
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        try:
            assert proc.stdout is not None
            while True:
                chunk = await proc.stdout.read(self.chunk_bytes)
                if not chunk:
                    break
                yield chunk
        finally:
            if proc.returncode is None:
                proc.terminate()
                await proc.wait()


class MobileAudioBuffer:
    def __init__(self):
        self.queue: asyncio.Queue[bytes] = asyncio.Queue(maxsize=100)

    async def push(self, data: bytes) -> None:
        if self.queue.full():
            _ = self.queue.get_nowait()
        await self.queue.put(data)

    async def stream(self) -> AsyncIterator[bytes]:
        while True:
            yield await self.queue.get()
