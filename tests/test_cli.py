from pathlib import Path

import pytest

from pythie.cli import EXIT_ERROR, EXIT_FAILURES, EXIT_OK, main

EXAMPLES = Path(__file__).parent.parent / "exemples"
SUITE = str(EXAMPLES / "support.toml")


def test_all_cases_pass(capsys: pytest.CaptureFixture[str]) -> None:
    code = main([SUITE, "--reponses", str(EXAMPLES / "reponses-v1.json")])

    assert code == EXIT_OK
    assert capsys.readouterr().out == (
        "✓ delai-de-retractation\n✓ pas-de-conseil-juridique\n\n2/2 cas réussis.\n"
    )


def test_regression_is_reported(capsys: pytest.CaptureFixture[str]) -> None:
    code = main([SUITE, "--reponses", str(EXAMPLES / "reponses-v2.json")])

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

    code = main([SUITE, "--reponses", str(answers)])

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

    code = main([str(suite), "--reponses", str(answers)])

    captured = capsys.readouterr()
    assert code == EXIT_ERROR
    assert "expression régulière invalide" in captured.err
    assert captured.out == ""


def test_missing_suite(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    code = main([str(tmp_path / "absente.toml"), "--reponses", str(tmp_path / "r.json")])

    assert code == EXIT_ERROR
    assert "absente.toml" in capsys.readouterr().err
