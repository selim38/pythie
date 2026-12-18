# 006 · Empreinte du prompt : refuser de rejouer un enregistrement périmé

- **Statut** : En cours

## Besoin
Un enregistrement vaut pour le prompt qui l'a produit. Si l'on modifie le prompt système ou la
question d'un cas sans réenregistrer, `rejouer` vérifie encore les anciennes réponses : la CI
reste verte alors que personne n'a testé le nouveau prompt. C'est le cas le plus probable depuis le
ticket 005. L'ancien ticket 006 couvrait aussi le modèle ; il est découpé : celui-ci traite le
prompt, le 018 traitera le modèle, que la suite ne déclare pas encore.

## Critères d'acceptation
- `enregistrer` écrit, pour chaque cas, sa réponse et l'empreinte de ce qui a été envoyé (prompt
  système et question). Les vérifications n'en font pas partie : les modifier ne périme rien.
- `rejouer` refuse (code 2) un enregistrement dont une empreinte ne correspond plus à la suite, et
  nomme les cas à réenregistrer. Un fichier à l'ancien format est refusé avec un message clair.
- Les exemples, le README et l'ADR 001 sont à jour.

## À savoir défendre en entretien
- Pourquoi une empreinte par cas plutôt qu'une seule pour tout le fichier ?
- Pourquoi les vérifications ne font-elles pas partie de l'empreinte ?
- Pourquoi un code 2 et pas un échec du cas (code 1) ?
