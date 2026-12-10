import time
from fastapi import FastAPI, File, UploadFile
import uvicorn
from typing import Annotated
import base64
from fastapi.middleware.cors import CORSMiddleware

from ptt_voice_assistant.services.speech_to_text import transcribe_audio
from ptt_voice_assistant.services.llm_intelligence import generate_response, generate_response_local_llm
from ptt_voice_assistant.services.text_to_speech import text_to_speech, strip_markdown

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5500", "http://localhost:5501"],  # dev server port,http://localhost:5500
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------
# Conversation history
# ---------------------------------------------------------
# Kept in memory for as long as this server process is running.
conversation_history = []

# Number of messages sent to the LLM on each request.
MAX_HISTORY_MESSAGES = 10

MIME_TO_EXT = {
    "audio/webm": "webm",
    "audio/ogg":  "ogg",
    "audio/mp4":  "mp4",
    "audio/mpeg": "mp3",
    "audio/wav":  "wav",
}

@app.post("/api/v1/chat")
async def chat(
    audio: Annotated[UploadFile, File()],
):
    start = time.monotonic()
    try:

        # -------------------------
        # 1. Read uploaded audio
        # -------------------------

        audio_data = await audio.read()

        # Derive a reliable extension from Content-Type, ignoring whatever
        # filename the client sent.
        content_type = (audio.content_type or "").split(";")[0].strip()
        ext = MIME_TO_EXT.get(content_type, "webm")
        safe_filename = f"audio.{ext}"

        # -------------------------
        # 2. Speech → Text
        # -------------------------

        user_text = await transcribe_audio(audio_data, safe_filename)

        conversation_history.append({
            "role": "user",
            "content": user_text,
        })

        latest_messages = conversation_history[-MAX_HISTORY_MESSAGES:]

        # -------------------------
        # 3. Text → LLM → Text
        # -------------------------

        assistant_text = await generate_response_local_llm(
            latest_messages#user_text
        )

        conversation_history.append({
            "role": "assistant",
            "content": assistant_text,
        })

        # -------------------------
        # 4. Text → Speech
        # -------------------------
        spoken_text = strip_markdown(assistant_text)
        response_audio = text_to_speech(spoken_text)
        #response_audio = await text_to_speech_bytes(assistant_text)

        # -------------------------
        # 5. Audio → Base64
        # -------------------------

        audio_base64 = base64.b64encode(
            response_audio
        ).decode("utf-8")

        response_time_ms = round((time.monotonic() - start) * 1000, 2)

        # -------------------------
        # 6. Return response
        # -------------------------

        return {
            "success": True,
            "message": "Audio successfully processed",
            "response_time_ms": response_time_ms,
            "user_text": user_text,
            "assistant_text": assistant_text,
            "audio_base64": audio_base64,
        }
    except Exception as e:
        response_time_ms = round((time.monotonic() - start) * 1000, 2)
        return {"success": False, "message": "Something went wrong", "response_time_ms": response_time_ms, "error": str(e)}

@app.get("/")
def root():
    return {"message": "Voice Assistant Server is up and running"}

def main():
    host = "0.0.0.0"
    port = 8000
    uvicorn.run(
        "ptt_voice_assistant.app.server:app",
        host=host,
        port=port,
        reload=False,
        proxy_headers=True,
        forwarded_allow_ips="*",
        loop="asyncio",   # ← explicitly use the policy we set above
    )