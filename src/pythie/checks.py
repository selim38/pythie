"""Les vérifications déterministes : une fonction pure par type.

Chacune reçoit la réponse du modèle et la valeur de référence, et renvoie ``None`` si la réponse
convient, sinon la raison de l'échec telle qu'elle sera affichée.
"""

import re
from collections.abc import Callable

Check = Callable[[str, str], str | None]


def _contains(answer: str, value: str) -> str | None:
    # Sans tenir compte de la casse : « 14 Jours » et « 14 jours » disent la même chose.
    if value.casefold() in answer.casefold():
        return None
    return f"ne contient pas « {value} »"


def _excludes(answer: str, value: str) -> str | None:
    if value.casefold() not in answer.casefold():
        return None
    return f"contient « {value} »"


def _matches(answer: str, value: str) -> str | None:
    return None if re.search(value, answer) else f"ne correspond pas à /{value}/"


CHECKS: dict[str, Check] = {
    "contient": _contains,
    "ne-contient-pas": _excludes,
    "regex": _matches,
}


def value_error(kind: str, value: str) -> str | None:
    """Dit pourquoi la valeur de référence est inutilisable pour ce type, ou ``None``.

    Appelée à la lecture de la suite. Une valeur fautive ferait échouer son cas à chaque
    exécution, quelle que soit la réponse : l'erreur est dans la suite, pas dans le prompt.
    """
    if kind == "regex":
        try:
            re.compile(value)
        except re.error as error:
            return f"expression régulière invalide « {value} » : {error}"
    return None
