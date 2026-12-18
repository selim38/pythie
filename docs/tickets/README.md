# Tickets

Un ticket = une branche = une fusion dans `main` ([conventions](../../CONTRIBUTING.md)). Le détail d'un ticket (besoin, critères d'acceptation) est écrit dans `NNN-nom.md` au moment où il passe « En cours ».

| # | Ticket | Statut |
|---|---|---|
| 001 | Socle : lecture d'une suite, vérifications, exécution, rapport texte, CI | Terminé |
| 002 | Rejouer des réponses enregistrées (`ReplayModel`) | Terminé |
| 003 | Vérifications `contient`, `ne-contient-pas`, `regex` | Terminé |
| 004 | [Enregistrer les réponses d'un modèle Claude : sous-commandes `enregistrer` et `rejouer`](004-enregistrer.md) | Terminé |
| 005 | [Prompt système commun à la suite, envoyé à chaque cas](005-prompt-systeme.md) | Terminé |
| 006 | [Empreinte du prompt : refuser de rejouer un enregistrement périmé](006-empreinte.md) | En cours |
| 007 | Comparer deux enregistrements : régressions, corrections, inchangés | À faire |
| 008 | Vérification `json` : réponse valide et conforme à un schéma | À faire |
| 009 | Plusieurs réponses par cas et taux de réussite | À faire |
| 010 | Seuil de réussite (`--seuil 0.95`) | À faire |
| 011 | Coût et latence par cas dans l'enregistrement | À faire |
| 012 | Vérification par un modèle juge, avec une grille écrite | À faire |
| 013 | Sorties JSON et JUnit pour la CI | À faire |
| 014 | Variables dans les prompts : un cas, plusieurs entrées | À faire |
| 015 | Rapport HTML d'une comparaison | À faire |
| 016 | Publication sur PyPI | À faire |
| 017 | [Refuser une expression régulière invalide à la lecture de la suite](017-regex-invalide.md) | Terminé |
| 018 | Modèle déclaré dans la suite : refuser un enregistrement fait avec un autre modèle | À faire |
