# services/llm.py
from typing import List, Dict
from ptt_voice_assistant.config.settings import LLM_MODEL
from ptt_voice_assistant.config.groq_client import client

async def generate_response(messages: List[Dict[str, str]]) -> str:

    system_message = { "role": "system", "content": ( "You are a helpful voice assistant. " "Keep responses concise and natural " "for spoken conversation." ), }

    llm_messages = [ system_message, *messages, ]

    response = await client.chat.completions.create( model=LLM_MODEL, messages=llm_messages, )

    # response = await client.chat.completions.create(
    #     model=LLM_MODEL,
    #     messages=[
    #         {
    #             "role": "system",
    #             "content": (
    #                 "You are a helpful voice assistant. "
    #                 "Keep responses concise and natural "
    #                 "for spoken conversation."
    #             ),
    #         },
    #         {
    #             "role": "user",
    #             "content": user_text,
    #         },
    #     ],
    # )

    return response.choices[0].message.content