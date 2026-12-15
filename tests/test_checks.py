import pytest

from pythie.checks import CHECKS, value_error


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


@pytest.mark.parametrize(
    ("kind", "value", "usable"),
    [
        ("regex", "médiateur|association", True),
        ("regex", "(14 jours", False),
        ("contient", "(14 jours", True),
        ("ne-contient-pas", "[", True),
    ],
)
def test_value_error(kind: str, value: str, usable: bool) -> None:
    assert (value_error(kind, value) is None) == usable


def test_value_error_quotes_the_expression_and_the_reason() -> None:
    problem = value_error("regex", "(14 jours")

    assert problem is not None
    assert problem.startswith("expression régulière invalide « (14 jours » : ")
