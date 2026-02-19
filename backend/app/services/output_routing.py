import asyncio
import os
import shlex


class OutputRoutingService:
    """Routes TTS audio to speaker + virtual mic through ffmpeg/device backends."""

    def __init__(self):
        self.platform = os.uname().sysname.lower()

    async def play(self, audio_bytes: bytes, virtual_mic_enabled: bool = True) -> None:
        if not audio_bytes:
            return
        tmp_file = '/tmp/realtime_tts.mp3'
        with open(tmp_file, 'wb') as f:
            f.write(audio_bytes)

        speaker_cmd = self._speaker_cmd(tmp_file)
        await self._run(speaker_cmd)
        if virtual_mic_enabled:
            vmic_cmd = self._virtual_mic_cmd(tmp_file)
            if vmic_cmd:
                await self._run(vmic_cmd)

    async def _run(self, cmd: str) -> None:
        proc = await asyncio.create_subprocess_exec(*shlex.split(cmd))
        await proc.wait()

    def _speaker_cmd(self, file_path: str) -> str:
        if self.platform.startswith('linux'):
            return f'ffplay -nodisp -autoexit -loglevel quiet {file_path}'
        return f'ffplay -nodisp -autoexit -loglevel quiet {file_path}'

    def _virtual_mic_cmd(self, file_path: str) -> str:
        if self.platform.startswith('linux'):
            return f'ffmpeg -y -loglevel quiet -i {file_path} -f pulse "VirtualMic"'
        if self.platform.startswith('darwin'):
            return f'ffmpeg -y -loglevel quiet -i {file_path} -f avfoundation "BlackHole 2ch"'
        return f'ffmpeg -y -loglevel quiet -i {file_path} -f dshow audio="CABLE Input (VB-Audio Virtual Cable)"'
