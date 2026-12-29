"""Runtime settings for upload handling and model scoring."""

import os

MAX_UPLOAD_BYTES = int(os.getenv("MAX_UPLOAD_MB", "5")) * 1024 * 1024
UPLOAD_TTL_SECONDS = int(os.getenv("UPLOAD_TTL_SECONDS", "1800"))
SENTENCE_MODEL_NAME = os.getenv(
    "SENTENCE_MODEL_NAME", "sentence-transformers/all-MiniLM-L6-v2"
)
SENTENCE_MODEL_DEVICE = os.getenv("SENTENCE_MODEL_DEVICE", "cpu")
API_BASE_URL = os.getenv("RESUME_ANALYZER_API_URL", "http://127.0.0.1:8000")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:3b")
