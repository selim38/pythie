"""Un faux serveur de l'API Anthropic, partagé par les tests : aucun appel ne sort de la machine."""

from collections.abc import Callable
from typing import Any

import anthropic
import httpx2


def message(content: list[dict[str, Any]], stop_reason: str = "end_turn") -> dict[str, Any]:
    """Une réponse de l'API Messages, réduite aux champs obligatoires."""
    return {
        "id": "msg_test",
        "type": "message",
        "role": "assistant",
        "model": "claude-opus-5-5",
        "content": content,
        "stop_reason": stop_reason,
        "stop_sequence": None,
        "usage": {"input_tokens": 10, "output_tokens": 20},
    }


def fake_api(handler: Callable[[httpx2.Request], httpx2.Response]) -> anthropic.Anthropic:
    """Un vrai client du SDK, branché sur un faux serveur : aucun appel ne sort de la machine."""
    return anthropic.Anthropic(
        api_key="cle-de-test",
        base_url="http://api.test",
        max_retries=0,
        http_client=anthropic.DefaultHttpxClient(transport=httpx2.MockTransport(handler)),
    )
