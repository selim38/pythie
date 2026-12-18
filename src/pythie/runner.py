"""Exécution d'une suite : une réponse par cas, puis toutes ses vérifications."""

from collections.abc import Iterable
from dataclasses import dataclass

from pythie.checks import CHECKS
from pythie.model import Model, ModelError, Recording
from pythie.suite import Case


@dataclass(frozen=True)
class CaseResult:
    """Le verdict d'un cas. ``failures`` vide veut dire réussi."""

    case_id: str
    failures: tuple[str, ...]

    @property
    def passed(self) -> bool:
        """Indique si toutes les vérifications du cas sont passées."""
        return not self.failures


def run(cases: Iterable[Case], model: Model) -> tuple[CaseResult, ...]:
    """Évalue chaque cas.

    Un cas sans réponse est un échec comme un autre : la suite va au bout, pour que le rapport
    montre tout ce qui ne va pas en une seule exécution.
    """
    results: list[CaseResult] = []
    for case in cases:
        try:
            answer = model.answer(case)
        except ModelError as error:
            results.append(CaseResult(case.id, (str(error),)))
            continue
        failures = (
            CHECKS[expectation.kind](answer, expectation.value) for expectation in case.expectations
        )
        results.append(CaseResult(case.id, tuple(f for f in failures if f is not None)))
    return tuple(results)


def record(cases: Iterable[Case], model: Model) -> dict[str, Recording]:
    """Demande au modèle une réponse par cas, dans l'ordre de la suite, avec l'empreinte du prompt.

    Contrairement à ``run``, la première erreur arrête tout : un enregistrement incomplet serait
    rejoué en CI comme s'il était complet, et chaque appel suivant coûterait pour rien.
    """
    return {case.id: Recording(case.fingerprint, model.answer(case)) for case in cases}
