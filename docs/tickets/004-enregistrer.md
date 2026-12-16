# 004 · Enregistrer les réponses d'un modèle Claude

- **Statut** : En cours

## Besoin
Pythie sait rejouer des réponses, mais il faut aujourd'hui les écrire à la main : l'outil ne sert à
personne d'autre. Ce ticket fait le premier geste de l'[ADR 001](../adr/001-enregistrer-puis-rejouer.md) :
interroger un vrai modèle et écrire le fichier de réponses que la CI rejouera. Il réunit l'ancien 004
(sous-commandes) et l'ancien 005 (appel à Claude), qui n'avaient pas de sens l'un sans l'autre ; le
prompt système passe au ticket 005.

## Critères d'acceptation
- `pythie enregistrer suite.toml --sortie reponses.json [--modele …]` envoie chaque prompt à Claude
  et écrit `{identifiant: réponse}` dans l'ordre de la suite, lisible dans un `git diff`.
- `pythie rejouer suite.toml --reponses reponses.json` fait ce que faisait `pythie` seul.
- Une erreur de l'API, l'absence d'identifiants ou un refus du modèle arrête l'enregistrement : code 2,
  le cas fautif dans le message, et aucun fichier à moitié écrit.
- Les tests n'appellent jamais l'API : un faux serveur HTTP répond à la place d'Anthropic.
- Le choix du SDK officiel et l'absence de modèle de repli sont écrits dans un ADR.

## À savoir défendre en entretien
- Pourquoi ne rien écrire du tout quand un seul cas échoue ?
- Pourquoi ne pas activer de modèle de repli en cas de refus, alors que la documentation le conseille ?
- Comment tester un client d'API sans réseau, et pourquoi au niveau HTTP plutôt qu'en remplaçant le client ?
