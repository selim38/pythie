# 005 · Prompt système commun à la suite

- **Statut** : En cours

## Besoin
Dans une application, le comportement d'un assistant tient surtout à son prompt système (rôle, ton,
interdits) ; les questions des utilisateurs varient. C'est donc lui qu'on modifie et qu'il faut tester.
Aujourd'hui `enregistrer` n'envoie que le prompt du cas : on ne peut pas tester le prompt qu'on déploie.

## Critères d'acceptation
- Une suite peut déclarer, avant ses cas, `systeme = "…"` : un texte non vide, sinon la suite est
  refusée à la lecture (code 2) avec un message qui nomme la clé.
- `enregistrer` l'envoie avec chaque cas dans le paramètre `system` de l'API ; sans `systeme`, la
  requête n'a pas de paramètre `system` (rien ne change pour les suites existantes).
- L'exemple du README et `exemples/support.toml` montrent la clé ; les limites assumées sont à jour.

## À savoir défendre en entretien
- Pourquoi le prompt système va-t-il dans un paramètre à part et pas dans un message ?
- Pourquoi n'envoie-t-on pas `system` du tout plutôt qu'un texte vide quand la suite n'en a pas ?
- Que se passe-t-il pour un enregistrement existant quand on modifie le prompt système (ticket 006) ?
