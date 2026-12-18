# ADR 001 : enregistrer les réponses, puis les rejouer

**Statut** : accepté (décembre 2026)

## Contexte

Tester un prompt demande d'appeler un modèle. Chaque appel coûte de l'argent, prend des secondes et ne renvoie pas deux fois la même chose. Une suite qui appelle l'API à chaque *push* devient lente, chère et instable : on finit par ne plus la lancer.

## Décision

Séparer deux moments.

1. **Enregistrer** : appeler le modèle sur chaque cas et écrire les réponses dans un fichier JSON `{identifiant du cas: réponse}`. C'est un geste volontaire, fait quand le prompt ou le modèle change.
2. **Rejouer** : appliquer les vérifications au fichier. C'est ce que fait la CI.

Le fichier de réponses est versionné avec le prompt.

Écarté : un cache transparent indexé par le contenu de la requête. Il règle le coût, mais cache l'état dans un répertoire que personne ne relit, alors qu'un fichier versionné se lit dans une revue de code.

## Conséquences

- La CI est gratuite, rapide et déterministe : un échec vient d'un changement, jamais du hasard.
- Changer un prompt produit un `git diff` des réponses, relisible comme du code.
- Le code ne dépend que du protocole `Model` ; `ReplayModel` en est la première implémentation, et les tests n'ont besoin d'aucune clé d'API.
- **Les réponses peuvent être périmées** si l'on modifie un prompt sans réenregistrer. Chaque réponse est donc stockée avec l'empreinte du prompt système et de la question (SHA-256, 16 caractères), et `rejouer` refuse un enregistrement qui ne correspond plus à la suite (ticket 006). Le modèle n'est pas encore vérifié (ticket 018).
- Une seule réponse par cas ne dit rien de la variabilité du modèle ; l'enregistrement devra pouvoir en contenir plusieurs.
