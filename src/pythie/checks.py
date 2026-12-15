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
    try:
        found = re.search(value, answer)
    except re.error as error:
        return f"expression régulière invalide « {value} » : {error}"
    return None if found else f"ne correspond pas à /{value}/"


CHECKS: dict[str, Check] = {
    "contient": _contains,
    "ne-contient-pas": _excludes,
    "regex": _matches,
}
