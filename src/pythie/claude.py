"""Interroger un modèle Claude par le SDK officiel d'Anthropic (voir docs/adr/002)."""

import anthropic

from pythie.model import ModelError
from pythie.suite import Case

DEFAULT_MODEL = "claude-opus-5-5"

# Assez pour une réponse longue sans risquer le délai d'expiration d'une requête non diffusée.
MAX_TOKENS = 16_000


class ClaudeModel:
    """Envoie chaque cas à Claude, avec le prompt système de la suite, et renvoie le texte.

    Les identifiants sont ceux du SDK : ``ANTHROPIC_API_KEY``, ou un profil ``ant auth login``.
    """

    def __init__(self, client: anthropic.Anthropic, model: str = DEFAULT_MODEL) -> None:
        """Crée le modèle ; le client est injecté pour que les tests le branchent sur un faux."""
        self._client = client
        self._model = model

    def answer(self, case: Case) -> str:
        """Renvoie la réponse de Claude au cas, ou lève ``ModelError`` avec la cause."""
        try:
            message = self._client.messages.create(
                model=self._model,
                max_tokens=MAX_TOKENS,
                messages=[{"role": "user", "content": case.prompt}],
                # Sans prompt système, pas de paramètre ``system`` du tout, plutôt qu'un texte
                # vide : la requête est exactement celle que l'application enverrait.
                system=case.system if case.system is not None else anthropic.omit,
            )
        except anthropic.AuthenticationError as error:
            raise ModelError(
                f"« {case.id} » : identifiants refusés par l'API ({error.status_code})"
            ) from error
        except anthropic.APIStatusError as error:
            raise ModelError(
                f"« {case.id} » : l'API a répondu {error.status_code} : {error.message}"
            ) from error
        except anthropic.APIConnectionError as error:
            raise ModelError(f"« {case.id} » : API injoignable : {error}") from error
        except anthropic.AnthropicError as error:  # identifiants absents, réponse illisible
            raise ModelError(f"« {case.id} » : {error}") from error

        # Refusée ou coupée, ce n'est pas une vraie réponse : la vérifier fausserait le test.
        if message.stop_reason == "refusal":
            raise ModelError(f"« {case.id} » : le modèle a refusé de répondre")
        if message.stop_reason == "max_tokens":
            raise ModelError(f"« {case.id} » : réponse coupée à {MAX_TOKENS} jetons")
        return "".join(block.text for block in message.content if block.type == "text")
