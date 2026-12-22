"""Replaceable text-generation adapters shared by application frontends."""

from __future__ import annotations

from collections.abc import Callable, Iterator
import json
from typing import Protocol

import requests


class TextGenerator(Protocol):
    def generate(self, prompt: str) -> str: ...


class CallableTextGenerator:
    def __init__(self, function: Callable[[str], str]) -> None:
        self.function = function
        self.last_usage: dict[str, int] = {}

    def generate(self, prompt: str) -> str:
        return self.function(prompt)


class OllamaTextGenerator:
    def __init__(self, model: str = "hf.co/aisingapore/Qwen-SEA-LION-v5-9B-GGUF:Q4_K_M", host: str = "http://127.0.0.1:11434",
                 timeout_seconds: int = 300) -> None:
        if not model:
            raise ValueError("OLLAMA_MODEL is required")
        self.model, self.host = model, host.rstrip("/")
        self.timeout_seconds = timeout_seconds
        self.context_window = 12288
        self.max_output_tokens = 2048 * 2
        self.last_usage: dict[str, int] = {}

    def load(self) -> None:
        response = requests.post(f"{self.host}/api/generate", json={"model": self.model, "keep_alive": -1},
                                 timeout=self.timeout_seconds)
        response.raise_for_status()

    def _chat(self, prompt: str, *, stream: bool) -> requests.Response:
        return requests.post(f"{self.host}/api/chat", json={
            "model": self.model, "messages": [{"role": "user", "content": prompt}],
            "stream": stream, "think": False, "keep_alive": -1,
            "options": {"num_ctx": self.context_window, "temperature": 0.1,
                        "num_predict": self.max_output_tokens},
        }, timeout=self.timeout_seconds, stream=stream)

    def _record_usage(self, payload: dict) -> None:
        prompt_tokens = int(payload.get("prompt_eval_count", 0) or 0)
        output_tokens = int(payload.get("eval_count", 0) or 0)
        self.last_usage = {"prompt_token_count": prompt_tokens, "candidates_token_count": output_tokens,
                           "total_token_count": prompt_tokens + output_tokens}

    def generate(self, prompt: str) -> str:
        with self._chat(prompt, stream=False) as response:
            response.raise_for_status()
            payload = response.json()
        self._record_usage(payload)
        text = (payload.get("message") or {}).get("content", "")
        if not isinstance(text, str) or not text.strip():
            raise RuntimeError("Ollama returned an empty response")
        return text.strip()

    def stream(self, prompt: str) -> Iterator[str]:
        has_text = False
        with self._chat(prompt, stream=True) as response:
            response.raise_for_status()
            for line in response.iter_lines():
                if not line:
                    continue
                payload = json.loads(line)
                if payload.get("error"):
                    raise RuntimeError(str(payload["error"]))
                text = (payload.get("message") or {}).get("content", "")
                if text:
                    has_text = has_text or bool(text.strip())
                    yield text
                if payload.get("done"):
                    self._record_usage(payload)
                    if not has_text:
                        raise RuntimeError("Ollama returned an empty response")
                    return
        raise RuntimeError("Ollama stream ended before completion")
