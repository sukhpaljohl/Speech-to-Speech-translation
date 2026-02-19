import asyncio
from typing import Dict

import httpx


class TranslationService:
    def __init__(self, mode: str = 'local'):
        self.mode = mode
        self.local_dictionary: Dict[str, Dict[str, str]] = {
            'en': {'hola': 'hello', 'bonjour': 'hello'},
            'es': {'hello': 'hola', 'good morning': 'buenos días'},
            'fr': {'hello': 'bonjour'},
        }

    @property
    def ready(self) -> bool:
        return True

    async def translate(self, text: str, source: str, target: str) -> str:
        if not text.strip() or source == target:
            return text

        if self.mode == 'cloud':
            try:
                async with httpx.AsyncClient(timeout=5) as client:
                    resp = await client.post(
                        'https://libretranslate.com/translate',
                        json={
                            'q': text,
                            'source': source if source != 'auto' else 'auto',
                            'target': target,
                            'format': 'text',
                        },
                    )
                    resp.raise_for_status()
                    return resp.json().get('translatedText', text)
            except Exception:
                return text

        await asyncio.sleep(0)
        dictionary = self.local_dictionary.get(target, {})
        return dictionary.get(text.lower(), text)
