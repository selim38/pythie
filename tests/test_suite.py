import re
from dataclasses import replace
from pathlib import Path

import pytest

from pythie.suite import Case, Expectation, SuiteError, load_suite

VALID = """
[[cas]]
id = "a"
prompt = "Question ?"
attendu = [{ type = "contient", valeur = "oui" }]
"""


def write(tmp_path: Path, content: str) -> Path:
    path = tmp_path / "suite.toml"
    path.write_text(content, encoding="utf-8")
    return path


def test_loads_cases(tmp_path: Path) -> None:
    assert load_suite(write(tmp_path, VALID)) == (
        Case(id="a", prompt="Question ?", expectations=(Expectation("contient", "oui"),)),
    )


def test_system_prompt_applies_to_every_case(tmp_path: Path) -> None:
    content = 'systeme = "Réponds en une phrase."\n' + VALID + VALID.replace('"a"', '"b"')

    cases = load_suite(write(tmp_path, content))

    assert [case.system for case in cases] == ["Réponds en une phrase."] * 2


def test_no_system_prompt_by_default(tmp_path: Path) -> None:
    assert load_suite(write(tmp_path, VALID))[0].system is None


@pytest.mark.parametrize(
    ("content", "fragment"),
    [
        ("", "aucun [[cas]]"),
        ("[[cas]]\nid = 'a'", "attendu"),
        ("[[cas]]\nprompt = 'q'\nattendu = [{ type = 'contient', valeur = 'x' }]", "« id »"),
        ("[[cas]]\nid = 'a'\nattendu = [{ type = 'contient', valeur = 'x' }]", "« prompt »"),
        ("[[cas]]\nid = 'a'\nprompt = 'q'\nattendu = []", "au moins une vérification"),
        (
            "[[cas]]\nid = 'a'\nprompt = 'q'\nattendu = [{ type = 'devine', valeur = 'x' }]",
            "devine",
        ),
        ("[[cas]]\nid = 'a'\nprompt = 'q'\nattendu = [{ type = 'contient' }]", "« valeur »"),
        (
            "[[cas]]\nid = 'a'\nprompt = 'q'\nattendu = [{ type = 'regex', valeur = '(14' }]",
            "(« a ») : expression régulière invalide « (14 »",
        ),
        (VALID + VALID, "utilisé deux fois"),
        ("systeme = ' '\n" + VALID, "« systeme » doit être un texte non vide"),
        ("systeme = 3\n" + VALID, "« systeme » doit être un texte non vide"),
        ("[[cas", "TOML invalide"),
    ],
)
def test_rejects_malformed_suite(tmp_path: Path, content: str, fragment: str) -> None:
    with pytest.raises(SuiteError, match=re.escape(fragment)):
        load_suite(write(tmp_path, content))


def test_error_names_the_faulty_case(tmp_path: Path) -> None:
    content = VALID + "\n[[cas]]\nid = 'b'\nprompt = 'q'\nattendu = []\n"
    with pytest.raises(SuiteError, match=r"cas n° 2 .*« b »"):
        load_suite(write(tmp_path, content))


def test_missing_file(tmp_path: Path) -> None:
    with pytest.raises(SuiteError, match=r"absente\.toml"):
        load_suite(tmp_path / "absente.toml")


BASE = Case(id="a", prompt="bc", expectations=(Expectation("contient", "x"),), system="a")


@pytest.mark.parametrize(
    ("other", "same"),
    [
        pytest.param(replace(BASE, system="autre"), False, id="prompt système modifié"),
        pytest.param(replace(BASE, system=None), False, id="prompt système retiré"),
        pytest.param(replace(BASE, prompt="autre"), False, id="question modifiée"),
        pytest.param(replace(BASE, system="ab", prompt="c"), False, id="découpage différent"),
        pytest.param(replace(BASE, id="b"), True, id="identifiant modifié"),
        pytest.param(
            replace(BASE, expectations=(Expectation("regex", "y"),)), True, id="vérifications"
        ),
    ],
)
def test_fingerprint_covers_what_is_sent_to_the_model(other: Case, same: bool) -> None:
    assert (other.fingerprint == BASE.fingerprint) is same
