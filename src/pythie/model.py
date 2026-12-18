"""Les sources de réponses. Tout ce que le reste du code sait d'un modèle tient dans ``Model``."""

import json
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol

from pythie.suite import Case


class ModelError(Exception):
    """Le modèle n'a pas pu répondre à un cas."""


class Model(Protocol):
    """Ce qui répond à un cas : un vrai modèle, ou des réponses enregistrées."""

    def answer(self, case: Case) -> str:
        """Renvoie la réponse au cas, ou lève ``ModelError``."""
        ...


@dataclass(frozen=True)
class Recording:
    """La réponse obtenue pour un cas, et l'empreinte du prompt qui l'a obtenue."""

    fingerprint: str
    answer: str


# Format d'un enregistrement, rappelé dans les messages d'erreur.
_FORMAT = '{"cas": {identifiant: {"empreinte": …, "reponse": …}}}'


class ReplayModel:
    """Rejoue des réponses enregistrées dans un fichier JSON (voir ``save_recordings``).

    C'est ce qui rend une suite gratuite et déterministe en CI : voir docs/adr/001.
    """

    def __init__(self, recordings: dict[str, Recording]) -> None:
        """Crée le modèle à partir de réponses déjà chargées."""
        self._recordings = recordings

    @classmethod
    def from_file(cls, path: Path) -> "ReplayModel":
        """Charge un enregistrement, en refusant tout ce qui ne suit pas le format attendu."""
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except OSError as error:
            raise ModelError(f"{path} : {error.strerror}") from error
        except json.JSONDecodeError as error:
            raise ModelError(f"{path} : JSON invalide : {error}") from error
        cases = data.get("cas") if isinstance(data, dict) else None
        if not isinstance(cases, dict) or not all(_is_recording(v) for v in cases.values()):
            raise ModelError(
                f"{path} : attendu {_FORMAT} ; un fichier d'une version précédente de Pythie "
                "doit être réenregistré"
            )
        return cls({id_: Recording(v["empreinte"], v["reponse"]) for id_, v in cases.items()})

    def check_fresh(self, cases: Iterable[Case]) -> None:
        """Refuse les réponses obtenues avec un autre prompt que celui de la suite.

        Rejouées, elles laisseraient la CI verte sans que personne ait testé le nouveau prompt.
        """
        stale = [
            case.id
            for case in cases
            if case.id in self._recordings
            and self._recordings[case.id].fingerprint != case.fingerprint
        ]
        if stale:
            names = ", ".join(f"« {case_id} »" for case_id in stale)
            raise ModelError(
                f"réponses périmées pour {names} : le prompt a changé depuis l'enregistrement, "
                "relancez « pythie enregistrer »"
            )

    def answer(self, case: Case) -> str:
        """Renvoie la réponse enregistrée pour ce cas."""
        try:
            return self._recordings[case.id].answer
        except KeyError:
            raise ModelError(f"aucune réponse enregistrée pour « {case.id} »") from None


def _is_recording(value: Any) -> bool:
    return (
        isinstance(value, dict)
        and isinstance(value.get("empreinte"), str)
        and isinstance(value.get("reponse"), str)
    )


def save_recordings(path: Path, recordings: dict[str, Recording]) -> None:
    """Écrit un enregistrement que ``ReplayModel.from_file`` relira.

    Indenté et sans échappement des accents : le fichier est versionné, et ce qui change entre
    deux enregistrements doit se lire dans un ``git diff``.
    """
    data = {
        "cas": {
            case_id: {"empreinte": r.fingerprint, "reponse": r.answer}
            for case_id, r in recordings.items()
        }
    }
    try:
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    except OSError as error:
        raise ModelError(f"{path} : {error.strerror}") from error
