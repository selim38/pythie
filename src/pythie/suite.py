"""Lecture d'une suite : des cas, et pour chacun ce que la réponse doit respecter."""

import hashlib
import json
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from pythie.checks import CHECKS, value_error


class SuiteError(Exception):
    """La suite est illisible ou mal formée. Le message désigne le cas fautif."""


@dataclass(frozen=True)
class Expectation:
    """Une vérification à appliquer à la réponse : son type et sa valeur de référence."""

    kind: str
    value: str


@dataclass(frozen=True)
class Case:
    """Un prompt et ce qu'on attend de sa réponse.

    ``system`` est le prompt système de la suite, le même pour tous ses cas, ou ``None``.
    """

    id: str
    prompt: str
    expectations: tuple[Expectation, ...]
    system: str | None = None

    @property
    def fingerprint(self) -> str:
        """Empreinte de ce qui est envoyé au modèle : le prompt système et la question.

        Les vérifications n'en font pas partie : on doit pouvoir les modifier et rejouer les mêmes
        réponses. Le JSON sépare les deux textes sans ambiguïté (« ab » + « c » ≠ « a » + « bc »).
        16 caractères suffisent : l'empreinte détecte un oubli, elle ne résiste pas à un attaquant.
        """
        sent = json.dumps([self.system, self.prompt], ensure_ascii=False)
        return hashlib.sha256(sent.encode("utf-8")).hexdigest()[:16]


def load_suite(path: Path) -> tuple[Case, ...]:
    """Lit une suite TOML et la valide entièrement avant la moindre exécution."""
    try:
        with path.open("rb") as file:
            data = tomllib.load(file)
    except OSError as error:
        raise SuiteError(f"{path} : {error.strerror}") from error
    except tomllib.TOMLDecodeError as error:
        raise SuiteError(f"{path} : TOML invalide : {error}") from error

    system = data.get("systeme")
    if system is not None and (not isinstance(system, str) or not system.strip()):
        raise SuiteError(f"{path} : « systeme » doit être un texte non vide")

    raw_cases = data.get("cas")
    if not isinstance(raw_cases, list) or not raw_cases:
        raise SuiteError(f"{path} : la suite ne contient aucun [[cas]]")

    cases: list[Case] = []
    seen: set[str] = set()
    for position, raw in enumerate(raw_cases, start=1):
        case = _parse_case(raw, system, where=f"{path} : cas n° {position}")
        if case.id in seen:
            raise SuiteError(f"{path} : l'identifiant « {case.id} » est utilisé deux fois")
        seen.add(case.id)
        cases.append(case)
    return tuple(cases)


def _parse_case(raw: Any, system: str | None, where: str) -> Case:
    if not isinstance(raw, dict):
        raise SuiteError(f"{where} : un cas est une table TOML")
    case_id = _text(raw, "id", where)
    where = f"{where} (« {case_id} »)"
    raw_expectations = raw.get("attendu")
    if not isinstance(raw_expectations, list) or not raw_expectations:
        raise SuiteError(f"{where} : « attendu » doit lister au moins une vérification")
    return Case(
        id=case_id,
        prompt=_text(raw, "prompt", where),
        expectations=tuple(_parse_expectation(item, where) for item in raw_expectations),
        system=system,
    )


def _parse_expectation(raw: Any, where: str) -> Expectation:
    if not isinstance(raw, dict):
        raise SuiteError(f"{where} : une vérification s'écrit {{ type = …, valeur = … }}")
    kind = _text(raw, "type", where)
    if kind not in CHECKS:
        known = ", ".join(sorted(CHECKS))
        raise SuiteError(f"{where} : type de vérification inconnu « {kind} » (connus : {known})")
    value = _text(raw, "valeur", where)
    problem = value_error(kind, value)
    if problem is not None:
        raise SuiteError(f"{where} : {problem}")
    return Expectation(kind=kind, value=value)


def _text(raw: dict[str, Any], key: str, where: str) -> str:
    value = raw.get(key)
    if not isinstance(value, str) or not value.strip():
        raise SuiteError(f"{where} : « {key} » est obligatoire et doit être un texte non vide")
    return value
