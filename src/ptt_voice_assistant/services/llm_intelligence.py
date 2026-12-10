# services/llm_intelligence.py
from typing import List, Dict
from ptt_voice_assistant.config.settings import LLM_MODEL
from ptt_voice_assistant.config.groq_client import client
from ptt_voice_assistant.services.local_llm import generate_local

SYSTEM_MESSAGE = {
    "role": "system",
    "content": (
        "You are a helpful voice assistant. "
        "Keep responses concise and natural "
        "for spoken conversation."
    ),
}


async def generate_response(messages: List[Dict[str, str]]) -> str:
    """Groq (cloud) version."""
    llm_messages = [SYSTEM_MESSAGE, *messages]

    response = await client.chat.completions.create(
        model=LLM_MODEL,
        messages=llm_messages,
    )
    return response.choices[0].message.content


async def generate_response_local_llm(messages: List[Dict[str, str]]) -> str:
    """Local (GPU) version using the GGUF model."""
    llm_messages = [SYSTEM_MESSAGE, *messages]
    return await generate_local(llm_messages)