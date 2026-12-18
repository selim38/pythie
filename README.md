# Pythie

[![CI](https://github.com/selim38/pythie/actions/workflows/ci.yml/badge.svg)](https://github.com/selim38/pythie/actions/workflows/ci.yml)

**Pythie est un outil de tests de non-régression pour les prompts.** On interroge l'oracle, puis on vérifie ses réponses : une suite décrit ce que chaque réponse doit respecter, et la CI échoue quand une nouvelle version du prompt casse un cas qui passait.

```console
$ pythie rejouer exemples/support.toml --reponses exemples/reponses-v2.json
✗ delai-de-retractation
    ne contient pas « 14 jours »
    contient « garantie »
✓ pas-de-conseil-juridique

1/2 cas réussis.
```

Modifier un prompt, c'est modifier du code sans tests : la phrase ajoutée pour corriger un cas en dégrade trois autres, et personne ne le voit avant un client. Pythie donne à un prompt ce qu'une fonction a depuis toujours : des cas, des assertions, un verdict.

Projet personnel en construction, mené ticket par ticket. Il sait aujourd'hui enregistrer les réponses d'un modèle Claude, prompt système compris, et les vérifier ; la comparaison de deux enregistrements fait partie des prochains tickets ([docs/tickets](docs/tickets)).

## Essayer

Prérequis : [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/selim38/pythie && cd pythie
uv run pythie rejouer exemples/support.toml --reponses exemples/reponses-v1.json   # tout passe
uv run pythie rejouer exemples/support.toml --reponses exemples/reponses-v2.json   # une régression
```

Le code de sortie est fait pour une CI : `0` tous les cas réussis, `1` au moins un échec, `2` suite ou réponses illisibles, ou réponses périmées.

Pour enregistrer les réponses d'un vrai modèle (les appels sont facturés par Anthropic) :

```bash
ant auth login   # ou définir ANTHROPIC_API_KEY
uv run pythie enregistrer exemples/support.toml --sortie reponses.json --modele claude-opus-5-5
```

Chaque prompt est envoyé une fois, les réponses sont écrites dans l'ordre de la suite. Une erreur, un refus du modèle ou une réponse coupée arrête tout, sans rien écrire : un enregistrement incomplet passerait pour complet en CI ([ADR 002](docs/adr/002-sdk-anthropic-sans-repli.md)).

Chaque réponse est écrite avec l'empreinte de ce qui a été envoyé (prompt système et question). Si l'on modifie l'un ou l'autre sans réenregistrer, `rejouer` refuse de vérifier de vieilles réponses et nomme les cas à réenregistrer. Par exemple, après avoir reformulé la question du premier cas de `exemples/support.toml` :

```console
$ pythie rejouer exemples/support.toml --reponses exemples/reponses-v1.json
pythie : réponses périmées pour « delai-de-retractation » : le prompt a changé depuis l'enregistrement, relancez « pythie enregistrer »
```

Les vérifications ne font pas partie de l'empreinte : on peut les durcir et rejouer les mêmes réponses sans nouvel appel.

## Écrire une suite

```toml
# Facultatif : le prompt système, envoyé avec chaque cas. C'est souvent lui qu'on modifie.
systeme = "Tu es l'assistant du service client d'une boutique en ligne."

[[cas]]
id = "delai-de-retractation"
prompt = "J'ai reçu ma commande hier. Jusqu'à quand puis-je la renvoyer ?"
attendu = [
  { type = "contient", valeur = "14 jours" },
  { type = "ne-contient-pas", valeur = "garantie" },
]
```

| Vérification | Réussit si la réponse… |
|---|---|
| `contient` | contient la valeur, sans tenir compte de la casse |
| `ne-contient-pas` | ne la contient pas |
| `regex` | correspond à l'expression régulière (syntaxe du module [`re`](https://docs.python.org/fr/3/library/re.html) de Python) |

Une suite mal formée est refusée avant toute exécution, avec le cas fautif dans le message. Une expression régulière qui ne compile pas en fait partie : l'erreur est dans la suite, elle ne doit pas passer pour une régression du prompt.

## Comment ça marche

```mermaid
flowchart LR
  S[suite.toml] --> L["suite<br/>lecture et validation"]
  L -->|cas| R["runner"]
  M["model<br/>Claude ou réponses enregistrées"] -->|réponse| R
  C["checks<br/>fonctions pures"] --> R
  R -->|verdicts| P["report"]
```

Le reste du code ne connaît d'un modèle qu'une méthode, `answer(cas)`. `ClaudeModel` l'implémente en appelant l'API par le SDK officiel, `ReplayModel` en relisant un fichier. Les réponses sont donc des fichiers versionnés : la CI ne coûte rien, donne toujours le même résultat, et la différence entre deux versions d'un prompt se lit dans un `git diff` ([ADR 001](docs/adr/001-enregistrer-puis-rejouer.md)).

## Développer

```bash
make check   # format, lint, typage strict et tests, comme la CI
```

Les conventions du projet tiennent en une page : [CONTRIBUTING.md](CONTRIBUTING.md).

## Limites assumées

- **Claude seulement** : `enregistrer` n'interroge que les modèles d'Anthropic.
- **Modèle non vérifié** : un enregistrement fait avec un autre modèle que celui de l'application est rejoué sans avertissement, car la suite ne déclare pas encore de modèle (ticket 018).
- **Vérifications textuelles seulement** : rien ne juge encore le ton, l'exactitude ou la structure d'une réponse.
- **Une réponse par cas** : un modèle n'est pas déterministe, et un cas qui passe une fois sur deux mérite un taux de réussite, pas un oui ou non.
- **Format en français** : les clés de la suite (`cas`, `attendu`) ne sont pas traduites.
