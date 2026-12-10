# services/local_llm.py
import re
from typing import Dict, List

import httpx

from ptt_voice_assistant.config.settings import LOCAL_LLM_URL
from ptt_voice_assistant.config import local_llm_config as cfg

BASE_URL = (LOCAL_LLM_URL or cfg.DEFAULT_BASE_URL).rstrip("/")

# One reusable client (keeps the connection open between requests)
_client = httpx.AsyncClient(base_url=BASE_URL, timeout=cfg.REQUEST_TIMEOUT)

_THINK_BLOCK = re.compile(r"<think>.*?</think>", re.DOTALL)
_THINK_UNCLOSED = re.compile(r"<think>.*", re.DOTALL)  # cut off by max_tokens


def _clean(text: str) -> str:
    if cfg.STRIP_THINKING:
        text = _THINK_BLOCK.sub("", text)
        text = _THINK_UNCLOSED.sub("", text)
    return text.strip()


async def generate_local(messages: List[Dict[str, str]]) -> str:
    """Send the chat to the local llama-server and return the reply text."""
    payload = {
        "model": "local",  # llama-server serves one model; the name is ignored
        "messages": messages,
        "max_tokens": cfg.MAX_TOKENS,
        "temperature": cfg.TEMPERATURE,
        "top_p": cfg.TOP_P,
        "top_k": cfg.TOP_K,
        "repeat_penalty": cfg.REPEAT_PENALTY,
        "chat_template_kwargs": {"enable_thinking": cfg.ENABLE_THINKING},
    }

    try:
        response = await _client.post("/v1/chat/completions", json=payload)
        response.raise_for_status()
    except httpx.ConnectError:
        raise RuntimeError(
            f"Cannot reach llama-server at {BASE_URL}. Is it running?"
        )

    data = response.json()
    return _clean(data["choices"][0]["message"]["content"] or "")