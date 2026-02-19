from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8', extra='ignore')

    app_name: str = 'Realtime Speech Translator'
    host: str = '0.0.0.0'
    port: int = 8000

    mode: str = Field(default='local', description='local or cloud')
    stt_model: str = 'base'
    source_language: str = 'auto'
    target_language: str = 'en'
    tts_voice: str = 'female_en'
    tts_speed: float = 1.0
    tts_pitch: float = 1.0

    push_to_talk: bool = False
    always_on: bool = True
    profanity_filter: bool = False

    enable_virtual_mic: bool = True
    output_device_name: str = 'default'
    virtual_mic_name: str = 'auto'


@lru_cache
def get_settings() -> Settings:
    return Settings()
