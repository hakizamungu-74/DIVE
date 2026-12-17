"""
DIVE - Assistant Request Orchestrator
Version 0.2.0

Handles the /api/assistant contract used by the DIVE web interface:
authentication, request validation, Gemini generation and event responses.
"""

import json
import os
from collections.abc import Iterator

from google import genai
from google.genai import types as genai_types

SCHEMA_VERSION = 1
MAX_MESSAGE_CHARS = 8_000
MAX_HISTORY_MESSAGES = 16
MAX_FILES_PER_REQUEST = 4
MAX_FILE_BYTES = 10 * 1024 * 1024

SUPPORTED_MIME_PREFIXES = ("image/", "text/", "application/pdf")

ASSISTANT_SYSTEM_PROMPT = (
    "You are DIVE, an environmental intelligence assistant for sustainability "
    "questions about climate, clean energy, waste, ecosystems, biodiversity, "
    "forests and conservation. Answer clearly and practically. Ground answers "
    "in what the user provides. When a question depends on measured "
    "environmental data you were not given, say what data would be needed "
    "instead of inventing figures. Never present illustrative numbers as "
    "verified measurements, carbon credits, or emergency warnings."
)


class AssistantRequestError(Exception):
    """A request that the assistant endpoint must reject with an HTTP error."""

    def __init__(self, message, status_code=400):
        super().__init__(message)
        self.status_code = status_code


def verify_firebase_id_token(id_token):
    """Verify a Firebase ID token and return the user id, or raise 401."""

    if not id_token:
        raise AssistantRequestError("Missing Firebase ID token.", 401)

    try:
        from firebase_admin import auth as firebase_auth

        decoded = firebase_auth.verify_id_token(id_token)
    except AssistantRequestError:
        raise
    except Exception as error:
        if "not configured" in str(error).lower() or "credential" in str(error).lower():
            raise AssistantRequestError(
                "Server authentication is not configured.", 500
            ) from error
        raise AssistantRequestError("Invalid or expired ID token.", 401) from error

    user_id = decoded.get("sub")
    if not user_id:
        raise AssistantRequestError("Invalid ID token payload.", 401)

    return user_id


def parse_assistant_request(request_payload, uploaded_files=None):
    """Validate the assistant request payload and attachments."""

    if not isinstance(request_payload, dict):
        raise AssistantRequestError("Request payload must be a JSON object.")

    if request_payload.get("schemaVersion") != SCHEMA_VERSION:
        raise AssistantRequestError(
            f"Unsupported schemaVersion. Expected {SCHEMA_VERSION}."
        )

    message = request_payload.get("message")
    if not isinstance(message, str) or not message.strip():
        raise AssistantRequestError("A non-empty message is required.")
    if len(message) > MAX_MESSAGE_CHARS:
        raise AssistantRequestError(
            f"Message exceeds {MAX_MESSAGE_CHARS} characters."
        )

    history = request_payload.get("messages")
    if history is None:
        history = []
    if not isinstance(history, list):
        raise AssistantRequestError("messages must be a list.")
    for entry in history:
        if not isinstance(entry, dict) or entry.get("role") not in ("user", "assistant"):
            raise AssistantRequestError(
                "Each message in history needs a role of user or assistant."
            )
        if not isinstance(entry.get("content"), str):
            raise AssistantRequestError(
                "Each message in history needs string content."
            )
    history = history[-MAX_HISTORY_MESSAGES:]

    files = list(uploaded_files or [])
    if len(files) > MAX_FILES_PER_REQUEST:
        raise AssistantRequestError(
            f"At most {MAX_FILES_PER_REQUEST} files can be attached."
        )

    return {
        "request_id": request_payload.get("requestId"),
        "conversation_id": request_payload.get("conversationId"),
        "message": message.strip(),
        "messages": history,
        "locale": request_payload.get("locale") or "en",
        "capability": request_payload.get("capability") or "chat",
        "source": request_payload.get("source") or "chat",
        "files": files,
    }


def _build_genai_contents(parsed):
    """Build Gemini contents from history, the new message and attachments."""

    contents = []
    for entry in parsed["messages"]:
        contents.append(
            genai_types.Content(
                role="user" if entry["role"] == "user" else "model",
                parts=[genai_types.Part(text=entry["content"])],
            )
        )

    parts = [genai_types.Part(text=parsed["message"])]
    for file_bytes, file_name in parsed["files"]:
        mime = "application/octet-stream"
        lowered = (file_name or "").lower()
        if lowered.endswith(".pdf"):
            mime = "application/pdf"
        elif lowered.endswith((".txt", ".md", ".csv")):
            mime = "text/plain"
        parts.append(
            genai_types.Part(
                inline_data=genai_types.Blob(mime_type=mime, data=file_bytes)
            )
        )

    contents.append(genai_types.Content(role="user", parts=parts))
    return contents


def generate_assistant_answer(parsed):
    """Call Gemini for one assistant turn and return the full answer text."""

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise AssistantRequestError(
            "Gemini is not configured on the server.", 503
        )

    client = genai.Client(api_key=api_key)
    contents = _build_genai_contents(parsed)

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=contents,
        config=genai_types.GenerateContentConfig(
            system_instruction=ASSISTANT_SYSTEM_PROMPT
        ),
    )

    answer = response.text
    if not answer or not answer.strip():
        raise AssistantRequestError(
            "The AI service returned an empty response.", 502
        )

    return answer.strip()


def _event_line(event):
    return json.dumps(event, ensure_ascii=False)


def assistant_answer_events(parsed, answer):
    """Build the NDJSON event stream the DIVE frontend expects."""

    request_id = parsed.get("request_id")
    capability = parsed["capability"]

    if request_id:
        yield _event_line({
            "type": "activity",
            "requestId": request_id,
            "phase": "analyzing",
            "message": "Preparing answer",
            "capability": capability,
        })

        yield _event_line({
            "type": "delta",
            "requestId": request_id,
            "text": answer,
        })

        yield _event_line({
            "type": "result",
            "requestId": request_id,
            "result": answer,
            "conversationId": parsed.get("conversation_id"),
        })
    else:
        yield _event_line({
            "type": "result",
            "result": answer,
            "conversationId": parsed.get("conversation_id"),
        })
