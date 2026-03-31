"""Optional local Ollama extraction for BlackBird. Personal, educational, and legitimate research use only."""

import json
from typing import Any

import aiohttp


class OllamaExtractor:
    def __init__(self, base_url: str, model: str) -> None:
        self.base_url = base_url.rstrip("/")
        self.model = model

    async def extract(self, page_markdown: str, schema_prompt: str) -> dict[str, Any]:
        prompt = (
            "You are a local data extraction engine. "
            "Return strictly valid JSON that follows the user's schema request.\n\n"
            f"Schema request:\n{schema_prompt}\n\n"
            f"Source content:\n{page_markdown[:24000]}"
        )
        payload = {"model": self.model, "prompt": prompt, "stream": False}
        async with aiohttp.ClientSession() as session:
            async with session.post(f"{self.base_url}/api/generate", json=payload, timeout=120) as resp:
                resp.raise_for_status()
                data = await resp.json()
                output = data.get("response", "{}")
        try:
            return json.loads(output)
        except json.JSONDecodeError:
            return {"raw": output}
