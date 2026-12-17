import json
from dataclasses import replace
from typing import Any

import httpx2
import pytest
from fake_anthropic import fake_api, message

from pythie.claude import ClaudeModel
from pythie.model import ModelError
from pythie.suite import Case

CASE = Case(id="delai", prompt="Jusqu'à quand puis-je renvoyer ma commande ?", expectations=())


def test_sends_the_prompt_and_returns_the_text() -> None:
    requests: list[dict[str, Any]] = []

    def handler(request: httpx2.Request) -> httpx2.Response:
        requests.append(json.loads(request.content))
        return httpx2.Response(200, json=message([{"type": "text", "text": "Sous 14 jours."}]))

    answer = ClaudeModel(fake_api(handler), model="claude-sonnet-5-5").answer(CASE)

    assert answer == "Sous 14 jours."
    assert requests[0]["model"] == "claude-sonnet-5-5"
    assert requests[0]["messages"] == [{"role": "user", "content": CASE.prompt}]


@pytest.mark.parametrize(
    ("system", "sent"),
    [("Tu es l'assistant du support.", "Tu es l'assistant du support."), (None, "absent")],
    ids=["prompt système", "sans prompt système"],
)
def test_sends_the_system_prompt_only_when_there_is_one(system: str | None, sent: str) -> None:
    requests: list[dict[str, Any]] = []

    def handler(request: httpx2.Request) -> httpx2.Response:
        requests.append(json.loads(request.content))
        return httpx2.Response(200, json=message([{"type": "text", "text": "Sous 14 jours."}]))

    ClaudeModel(fake_api(handler)).answer(replace(CASE, system=system))

    assert requests[0].get("system", "absent") == sent


def test_joins_text_blocks_and_skips_thinking() -> None:
    content = [
        {"type": "thinking", "thinking": "", "signature": "sig"},
        {"type": "text", "text": "Sous "},
        {"type": "text", "text": "14 jours."},
    ]
    model = ClaudeModel(fake_api(lambda _: httpx2.Response(200, json=message(content))))

    assert model.answer(CASE) == "Sous 14 jours."


@pytest.mark.parametrize(
    ("response", "error"),
    [
        (
            httpx2.Response(
                401,
                json={"type": "error", "error": {"type": "authentication_error", "message": "x"}},
            ),
            "identifiants refusés",
        ),
        (
            httpx2.Response(
                529,
                json={
                    "type": "error",
                    "error": {"type": "overloaded_error", "message": "surchargé"},
                },
            ),
            "529",
        ),
        (httpx2.Response(200, json=message([], stop_reason="refusal")), "refusé de répondre"),
        (
            httpx2.Response(
                200, json=message([{"type": "text", "text": "Sous"}], stop_reason="max_tokens")
            ),
            "coupée",
        ),
    ],
    ids=["clé refusée", "API surchargée", "refus du modèle", "réponse coupée"],
)
def test_failures_name_the_case(response: httpx2.Response, error: str) -> None:
    model = ClaudeModel(fake_api(lambda _: response))

    with pytest.raises(ModelError, match=error) as raised:
        model.answer(CASE)
    assert "« delai »" in str(raised.value)


def test_unreachable_api() -> None:
    def handler(request: httpx2.Request) -> httpx2.Response:
        raise httpx2.ConnectError("connexion refusée", request=request)

    with pytest.raises(ModelError, match="injoignable"):
        ClaudeModel(fake_api(handler)).answer(CASE)
