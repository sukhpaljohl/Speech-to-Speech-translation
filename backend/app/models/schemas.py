from pydantic import BaseModel


class TranslationConfig(BaseModel):
    source_language: str = 'auto'
    target_language: str = 'en'
    voice: str = 'female_en'
    speed: float = 1.0
    pitch: float = 1.0
    input_source: str = 'system'  # system | microphone | mobile
    output_speaker: str = 'default'
    virtual_mic_enabled: bool = True


class TranscriptMessage(BaseModel):
    partial_text: str = ''
    final_text: str = ''
    translated_text: str = ''
    detected_language: str = ''


class HealthStatus(BaseModel):
    status: str
    stt_ready: bool
    tts_ready: bool
    translation_ready: bool
