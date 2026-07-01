"""Client for the local Ollama model.

Calls Ollama in JSON mode so the response parses reliably, and raises
friendly errors when Ollama isn't running or the model is missing.
"""
import json
import os

import requests

from .prompt import build_prompt

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434").rstrip("/")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "qwen2.5:7b")


class OllamaError(Exception):
    """Raised for any problem talking to the local model."""


def structure_notes(notes: str, title: str = "", doc_type: str = "Auto-detect",
                    audience: str = "Internal", tone: str = "Neutral, professional") -> dict:
    prompt = build_prompt(notes, title, doc_type, audience, tone)

    try:
        response = requests.post(
            f"{OLLAMA_URL}/api/generate",
            json={
                "model": OLLAMA_MODEL,
                "prompt": prompt,
                "format": "json",
                "stream": False,
                "options": {"temperature": 0.2},
            },
            timeout=180,
        )
    except requests.exceptions.ConnectionError:
        raise OllamaError(
            f'Couldn\'t reach Ollama at {OLLAMA_URL}. Is it running? Start it with "ollama serve".'
        )
    except requests.exceptions.Timeout:
        raise OllamaError("The model took too long to respond. Try again or shorten the notes.")

    if response.status_code == 404:
        raise OllamaError(
            f'The model "{OLLAMA_MODEL}" isn\'t installed. Run "ollama pull {OLLAMA_MODEL}" and try again.'
        )
    if not response.ok:
        raise OllamaError(f"Ollama returned {response.status_code}. {response.text[:300]}")

    try:
        payload = response.json()
        return json.loads(payload["response"])
    except (ValueError, KeyError):
        raise OllamaError("The model's response wasn't valid JSON. Try again, or shorten the notes.")
