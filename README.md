# Pythie

[![CI](https://github.com/selim38/pythie/actions/workflows/ci.yml/badge.svg)](https://github.com/selim38/pythie/actions/workflows/ci.yml)

**Pythie est un outil de tests de non-régression pour les prompts.** On interroge l'oracle, puis on vérifie ses réponses : une suite décrit ce que chaque réponse doit respecter, et la CI échoue quand une nouvelle version du prompt casse un cas qui passait.

```console
$ pythie exemples/support.toml --reponses exemples/reponses-v2.json
✗ delai-de-retractation
    ne contient pas « 14 jours »
    contient « garantie »
✓ pas-de-conseil-juridique

1/2 cas réussis.
```

Modifier un prompt, c'est modifier du code sans tests : la phrase ajoutée pour corriger un cas en dégrade trois autres, et personne ne le voit avant un client. Pythie donne à un prompt ce qu'une fonction a depuis toujours : des cas, des assertions, un verdict.

Projet personnel en construction, mené ticket par ticket. Il sait aujourd'hui vérifier des réponses enregistrées ; l'appel à un vrai modèle et la comparaison de deux exécutions sont les prochains tickets ([docs/tickets](docs/tickets)).

## Essayer

Prérequis : [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/selim38/pythie && cd pythie
uv run pythie exemples/support.toml --reponses exemples/reponses-v1.json   # tout passe
uv run pythie exemples/support.toml --reponses exemples/reponses-v2.json   # une régression
```

Le code de sortie est fait pour une CI : `0` tous les cas réussis, `1` au moins un échec, `2` suite ou réponses illisibles.

## Écrire une suite

```toml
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
  M["model<br/>réponses enregistrées"] -->|réponse| R
  C["checks<br/>fonctions pures"] --> R
  R -->|verdicts| P["report"]
```

Le reste du code ne connaît d'un modèle qu'une méthode, `answer(cas)`. Aujourd'hui elle rejoue un fichier ; demain elle appellera une API et enregistrera ce fichier. Les réponses sont donc des fichiers versionnés : la CI ne coûte rien, donne toujours le même résultat, et la différence entre deux versions d'un prompt se lit dans un `git diff` ([ADR 001](docs/adr/001-enregistrer-puis-rejouer.md)).

## Développer

```bash
make check   # format, lint, typage strict et tests, comme la CI
```

Les conventions du projet tiennent en une page : [CONTRIBUTING.md](CONTRIBUTING.md).

## Limites assumées

- **Aucun modèle n'est appelé** : les réponses doivent être enregistrées à la main. C'est le premier ticket à venir.
- **Vérifications textuelles seulement** : rien ne juge encore le ton, l'exactitude ou la structure d'une réponse.
- **Une réponse par cas** : un modèle n'est pas déterministe, et un cas qui passe une fois sur deux mérite un taux de réussite, pas un oui ou non.
- **Format en français** : les clés de la suite (`cas`, `attendu`) ne sont pas traduites.
