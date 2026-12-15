import pytest

from pythie.checks import CHECKS


@pytest.mark.parametrize(
    ("kind", "answer", "value", "passes"),
    [
        ("contient", "Vous avez 14 jours.", "14 jours", True),
        ("contient", "Vous avez 14 JOURS.", "14 jours", True),
        ("contient", "Vous avez deux semaines.", "14 jours", False),
        ("ne-contient-pas", "Vous avez 14 jours.", "garantie", True),
        ("ne-contient-pas", "La Garantie s'applique.", "garantie", False),
        ("regex", "Saisissez le médiateur.", "médiateur|association", True),
        ("regex", "Portez plainte.", "médiateur|association", False),
        ("regex", "Réponse en 3 points", r"\d points", True),
    ],
)
def test_check(kind: str, answer: str, value: str, passes: bool) -> None:
    assert (CHECKS[kind](answer, value) is None) == passes


def test_failure_names_the_expected_value() -> None:
    assert CHECKS["contient"]("rien", "14 jours") == "ne contient pas « 14 jours »"


def test_invalid_regex_is_a_failure_not_a_crash() -> None:
    failure = CHECKS["regex"]("texte", "(")
    assert failure is not None
    assert "invalide" in failure
