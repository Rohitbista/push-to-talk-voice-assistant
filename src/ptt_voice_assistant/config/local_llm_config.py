# config/local_llm_config.py
# Settings for talking to the local llama-server.
# GPU layers / context size are set in the llama-server command, not here:
#   llama-server.exe -m "<model>.gguf" -ngl 99 -c 4096 --port 8080 --jinja

# ---------- Connection ----------
# Used if LOCAL_LLM_URL is not set in .env
DEFAULT_BASE_URL = "http://localhost:8080"

# Seconds to wait for a reply before giving up
REQUEST_TIMEOUT = 120.0

# ---------- Generation ----------
# Shorter = faster replies. Voice answers should be short anyway.
MAX_TOKENS = 256
TEMPERATURE = 0.7
TOP_P = 0.9
TOP_K = 40
REPEAT_PENALTY = 1.1

# ---------- Qwen "thinking" ----------
# Sent with every request, so you don't need the --chat-template-kwargs flag
# in the server command. Set True if you want the model to reason first (slower).
ENABLE_THINKING = False

# Safety net: remove any <think>...</think> text that still comes back,
# so TTS never reads it aloud.
STRIP_THINKING = True