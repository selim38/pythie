# 017 · Refuser une expression régulière invalide à la lecture de la suite

- **Statut** : En cours

## Besoin
Le README promet qu'une suite mal formée est refusée avant toute exécution. C'est faux pour une
vérification `regex` dont l'expression ne compile pas : la suite se charge, le cas échoue à chaque
exécution quelle que soit la réponse, et Pythie sort en `1`. Pour une CI, `1` veut dire « le prompt
a régressé » : on cherche la faute dans le prompt alors qu'elle est dans la suite.

## Critères d'acceptation
- Une expression invalide est refusée par `load_suite`, avec le cas fautif et l'erreur de `re`
  dans le message ; la commande sort en `2` sans rien exécuter.
- La règle de validité vit avec la vérification, dans `checks.py`, pas dans la lecture du TOML.
- Le README dit quelle syntaxe d'expression régulière est attendue.

## À savoir défendre en entretien
- Pourquoi les codes de sortie `1` et `2` doivent-ils rester distincts pour une CI ?
- Pourquoi valider à la lecture plutôt que laisser le cas échouer à l'exécution ?
