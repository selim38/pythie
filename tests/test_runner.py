from pythie.model import ReplayModel
from pythie.runner import CaseResult, run
from pythie.suite import Case, Expectation

CASE = Case(
    id="delai",
    prompt="Sous combien de jours ?",
    expectations=(Expectation("contient", "14 jours"), Expectation("ne-contient-pas", "garantie")),
)


def test_case_passes_when_every_expectation_holds() -> None:
    results = run([CASE], ReplayModel({"delai": "Sous 14 jours."}))

    assert results == (CaseResult("delai", ()),)
    assert results[0].passed


def test_case_reports_every_failed_expectation() -> None:
    results = run([CASE], ReplayModel({"delai": "La garantie couvre deux semaines."}))

    assert results[0].failures == ("ne contient pas « 14 jours »", "contient « garantie »")


def test_missing_answer_fails_the_case_and_the_suite_continues() -> None:
    other = Case(id="autre", prompt="?", expectations=(Expectation("contient", "oui"),))

    results = run([CASE, other], ReplayModel({"autre": "oui"}))

    assert results[0].failures == ("aucune réponse enregistrée pour « delai »",)
    assert results[1].passed
