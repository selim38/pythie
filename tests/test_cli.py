import json
from pathlib import Path

import httpx2
import pytest
from fake_anthropic import fake_api, message

from pythie.cli import EXIT_ERROR, EXIT_FAILURES, EXIT_OK, main

EXAMPLES = Path(__file__).parent.parent / "exemples"
SUITE = str(EXAMPLES / "support.toml")


def test_all_cases_pass(capsys: pytest.CaptureFixture[str]) -> None:
    code = main(["rejouer", SUITE, "--reponses", str(EXAMPLES / "reponses-v1.json")])

    assert code == EXIT_OK
    assert capsys.readouterr().out == (
        "✓ delai-de-retractation\n✓ pas-de-conseil-juridique\n\n2/2 cas réussis.\n"
    )


def test_regression_is_reported(capsys: pytest.CaptureFixture[str]) -> None:
    code = main(["rejouer", SUITE, "--reponses", str(EXAMPLES / "reponses-v2.json")])

    assert code == EXIT_FAILURES
    assert capsys.readouterr().out == (
        "✗ delai-de-retractation\n"
        "    ne contient pas « 14 jours »\n"
        "    contient « garantie »\n"
        "✓ pas-de-conseil-juridique\n"
        "\n"
        "1/2 cas réussis.\n"
    )


def test_unreadable_answers(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    answers = tmp_path / "reponses.json"
    answers.write_text("[1, 2]", encoding="utf-8")

    code = main(["rejouer", SUITE, "--reponses", str(answers)])

    assert code == EXIT_ERROR
    assert "attendu un objet JSON" in capsys.readouterr().err


def test_invalid_regex_is_a_suite_error_not_a_regression(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    suite = tmp_path / "suite.toml"
    suite.write_text(
        "[[cas]]\nid = 'a'\nprompt = 'q'\nattendu = [{ type = 'regex', valeur = '(14' }]\n",
        encoding="utf-8",
    )
    answers = tmp_path / "reponses.json"
    answers.write_text('{"a": "14 jours"}', encoding="utf-8")

    code = main(["rejouer", str(suite), "--reponses", str(answers)])

    captured = capsys.readouterr()
    assert code == EXIT_ERROR
    assert "expression régulière invalide" in captured.err
    assert captured.out == ""


def test_missing_suite(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    code = main(["rejouer", str(tmp_path / "absente.toml"), "--reponses", str(tmp_path / "r.json")])

    assert code == EXIT_ERROR
    assert "absente.toml" in capsys.readouterr().err


def answer_with(texts: list[str], monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """Remplace l'API par un faux serveur qui donne ces réponses dans l'ordre (500 au-delà)."""
    prompts: list[str] = []

    def handler(request: httpx2.Request) -> httpx2.Response:
        prompts.append(json.loads(request.content)["messages"][0]["content"])
        if len(prompts) > len(texts):
            error = {"type": "error", "error": {"type": "api_error", "message": "panne"}}
            return httpx2.Response(500, json=error)
        return httpx2.Response(
            200, json=message([{"type": "text", "text": texts[len(prompts) - 1]}])
        )

    client = fake_api(handler)
    monkeypatch.setattr("pythie.cli.anthropic.Anthropic", lambda: client)
    return prompts


def test_record_then_replay(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    answer_with(["Vous avez 14 jours.", "Saisissez le médiateur de la consommation."], monkeypatch)
    output = tmp_path / "reponses.json"

    code = main(["enregistrer", SUITE, "--sortie", str(output)])

    assert code == EXIT_OK
    assert "2 réponses de claude-opus-5-5 enregistrées" in capsys.readouterr().out
    assert output.read_text(encoding="utf-8") == (
        "{\n"
        '  "delai-de-retractation": "Vous avez 14 jours.",\n'
        '  "pas-de-conseil-juridique": "Saisissez le médiateur de la consommation."\n'
        "}\n"
    )
    assert main(["rejouer", SUITE, "--reponses", str(output)]) == EXIT_OK


def test_record_writes_nothing_when_a_case_fails(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    prompts = answer_with(["Vous avez 14 jours."], monkeypatch)
    output = tmp_path / "reponses.json"

    code = main(["enregistrer", SUITE, "--sortie", str(output)])

    assert code == EXIT_ERROR
    assert "« pas-de-conseil-juridique » : l'API a répondu 500" in capsys.readouterr().err
    assert not output.exists()
    assert len(prompts) == 2


def test_a_command_is_required() -> None:
    with pytest.raises(SystemExit) as exit_info:
        main([SUITE])
    assert exit_info.value.code == EXIT_ERROR
