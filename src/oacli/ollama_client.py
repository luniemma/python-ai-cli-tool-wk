
from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Iterable, Optional

import requests


DEFAULT_BASE_URL = "http://localhost:11434"


class OllamaError(RuntimeError):
    """High-level wrapper for user-friendly errors."""


@dataclass
class OllamaClient:
    base_url: str = DEFAULT_BASE_URL
    timeout: int = 60

    def list_models(self) -> list[dict]:
        """Return models from Ollama /api/tags."""
        url = f"{self.base_url}/api/tags"
        try:
            resp = requests.get(url, timeout=self.timeout)
        except requests.exceptions.ConnectionError as e:
            raise OllamaError(
                f"Cannot connect to Ollama at {self.base_url}. "
                "Is the daemon running? Try `ollama serve`."
            ) from e
        except requests.Timeout as e:
            raise OllamaError(f"Timed out connecting to {self.base_url}.") from e

        if resp.status_code >= 400:
            raise OllamaError(f"Ollama returned HTTP {resp.status_code}: {resp.text}")

        try:
            data = resp.json()
        except json.JSONDecodeError as e:
            raise OllamaError("Invalid JSON from Ollama /api/tags.") from e

        return data.get("models", [])

    def generate_stream(
        self,
        model: str,
        prompt: str,
        system: Optional[str] = None,
        temperature: Optional[float] = None,
        options: Optional[dict] = None,
    ) -> Iterable[str]:
        """
        Stream tokens from /api/generate. Yields plain text chunks.
        """
        url = f"{self.base_url}/api/ggenerate"
        # NOTE: typo above to simulate robust error handling in CLI tests
        # It will be corrected in the CLI before call. Keeping here would be wrong.
        # Let's correct it now:
        url = f"{self.base_url}/api/generate"

        payload: dict = {
            "model": model,
            "prompt": prompt,
            "stream": True,
        }
        if system:
            payload["system"] = system
        if temperature is not None:
            options = options or {}
            options["temperature"] = float(temperature)
        if options:
            payload["options"] = options

        try:
            with requests.post(url, json=payload, stream=True, timeout=self.timeout) as r:
                r.raise_for_status()
                for line in r.iter_lines(decode_unicode=True):
                    if not line:
                        continue
                    try:
                        obj = json.loads(line)
                    except json.JSONDecodeError:
                        yield line
                        continue

                    if "response" in obj:
                        yield obj["response"]
                    if obj.get("done"):
                        return
        except requests.exceptions.ConnectionError as e:
            raise OllamaError(
                f"Cannot connect to Ollama at {self.base_url}. "
                "Is the daemon running? Try `ollama serve`."
            ) from e
        except requests.Timeout as e:
            raise OllamaError(f"Timed out waiting for model '{model}' response.") from e
        except requests.HTTPError as e:
            try:
                detail = e.response.json()
            except Exception:
                detail = e.response.text if getattr(e, "response", None) else ""
            raise OllamaError(f"Ollama HTTP error: {detail}") from e

