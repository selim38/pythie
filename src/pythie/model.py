"""Les sources de réponses. Tout ce que le reste du code sait d'un modèle tient dans ``Model``."""

import json
from pathlib import Path
from typing import Protocol

from pythie.suite import Case


class ModelError(Exception):
    """Le modèle n'a pas pu répondre à un cas."""


class Model(Protocol):
    """Ce qui répond à un cas : un vrai modèle, ou des réponses enregistrées."""

    def answer(self, case: Case) -> str:
        """Renvoie la réponse au cas, ou lève ``ModelError``."""
        ...


class ReplayModel:
    """Rejoue des réponses enregistrées dans un fichier JSON ``{identifiant du cas: réponse}``.

    C'est ce qui rend une suite gratuite et déterministe en CI : voir docs/adr/001.
    """

    def __init__(self, answers: dict[str, str]) -> None:
        """Crée le modèle à partir de réponses déjà chargées."""
        self._answers = answers

    @classmethod
    def from_file(cls, path: Path) -> "ReplayModel":
        """Charge un enregistrement, en refusant tout ce qui n'est pas ``{texte: texte}``."""
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except OSError as error:
            raise ModelError(f"{path} : {error.strerror}") from error
        except json.JSONDecodeError as error:
            raise ModelError(f"{path} : JSON invalide : {error}") from error
        if not isinstance(data, dict) or not all(isinstance(v, str) for v in data.values()):
            raise ModelError(f"{path} : attendu un objet JSON {{identifiant: réponse}}")
        return cls(data)

    def answer(self, case: Case) -> str:
        """Renvoie la réponse enregistrée pour ce cas."""
        try:
            return self._answers[case.id]
        except KeyError:
            raise ModelError(f"aucune réponse enregistrée pour « {case.id} »") from None
