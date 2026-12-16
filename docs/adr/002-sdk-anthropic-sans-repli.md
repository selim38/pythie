# ADR 002 : le SDK officiel d'Anthropic, sans modèle de repli

**Statut** : accepté (décembre 2026)

## Contexte

`pythie enregistrer` interroge Claude une fois par cas ([ADR 001](001-enregistrer-puis-rejouer.md)). Il faut un client HTTP, des identifiants, des nouvelles tentatives sur les erreurs passagères, et une conduite à tenir quand le modèle refuse ou se tait.

## Décision

- **Le SDK officiel `anthropic`**, seule dépendance d'exécution du projet. Il apporte les types de la réponse, les erreurs typées par statut, les nouvelles tentatives sur 429 et 5xx, et la recherche des identifiants (`ANTHROPIC_API_KEY` ou profil `ant auth login`) : autant de code qu'on n'écrit pas et qu'on ne maintient pas.
- **Le client est injecté** dans `ClaudeModel`. Les tests construisent un vrai client branché sur un faux serveur HTTP (`MockTransport`) : la requête réellement envoyée et la lecture de la réponse sont testées, sans réseau ni clé.
- **Aucun modèle de repli.** L'API sait rejouer une requête refusée sur un autre modèle ; Pythie ne l'active pas. Un enregistrement doit contenir les réponses du modèle demandé, sinon on teste un modèle et on en déploie un autre. Un refus est une erreur, avec le cas en cause.
- **Tout ou rien.** La première erreur arrête l'enregistrement et rien n'est écrit : un fichier incomplet serait rejoué en CI comme s'il était complet.

## Conséquences

- Les réponses refusées ou coupées par la limite de jetons ne sont jamais vérifiées comme des réponses normales.
- Une erreur au dernier cas d'une longue suite fait perdre les appels précédents ; reprendre un enregistrement interrompu pourra venir plus tard si le besoin apparaît.
- Les autres fournisseurs de modèles passeraient par une autre implémentation du protocole `Model`, sans toucher au reste.
