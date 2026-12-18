"""Ligne de commande de Pythie : ``enregistrer`` interroge un modèle, ``rejouer`` vérifie."""

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

import anthropic

from pythie.claude import DEFAULT_MODEL, ClaudeModel
from pythie.model import ModelError, ReplayModel, save_recordings
from pythie.report import render_text
from pythie.runner import record, run
from pythie.suite import SuiteError, load_suite

# Une CI doit distinguer « le prompt a régressé » de « Pythie n'a pas pu s'exécuter ».
EXIT_OK = 0
EXIT_FAILURES = 1
EXIT_ERROR = 2


def main(argv: Sequence[str] | None = None) -> int:
    """Point d'entrée : renvoie le code de sortie."""
    args = _parser().parse_args(argv)
    try:
        cases = load_suite(args.suite)
        if args.command == "enregistrer":
            answers = record(cases, ClaudeModel(anthropic.Anthropic(), model=args.modele))
            save_recordings(args.sortie, answers)
            print(f"{len(answers)} réponses de {args.modele} enregistrées dans {args.sortie}.")
            return EXIT_OK
        model = ReplayModel.from_file(args.reponses)
        model.check_fresh(cases)
    except (SuiteError, ModelError) as error:
        print(f"pythie : {error}", file=sys.stderr)
        return EXIT_ERROR

    results = run(cases, model)
    sys.stdout.write(render_text(results))
    return EXIT_OK if all(result.passed for result in results) else EXIT_FAILURES


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pythie",
        description="Tests de non-régression pour les prompts : on enregistre les réponses d'un "
        "modèle, puis on les vérifie à chaque changement.",
    )
    commands = parser.add_subparsers(dest="command", required=True, metavar="COMMANDE")

    save = commands.add_parser(
        "enregistrer",
        help="interroge Claude sur chaque cas et écrit ses réponses",
        epilog="Codes de sortie : 0 réponses écrites, 2 suite illisible ou appel impossible "
        "(rien n'est écrit). Identifiants : ANTHROPIC_API_KEY ou « ant auth login ».",
    )
    save.add_argument("suite", type=Path, help="fichier TOML décrivant les cas")
    save.add_argument(
        "--sortie", type=Path, required=True, metavar="FICHIER", help="fichier JSON à écrire"
    )
    save.add_argument(
        "--modele",
        default=DEFAULT_MODEL,
        help=f"modèle Claude interrogé (défaut : {DEFAULT_MODEL})",
    )

    replay = commands.add_parser(
        "rejouer",
        help="vérifie des réponses enregistrées, sans appeler de modèle",
        epilog="Codes de sortie : 0 tous les cas réussis, 1 au moins un échec, 2 suite ou "
        "réponses illisibles, ou réponses obtenues avec un autre prompt.",
    )
    replay.add_argument("suite", type=Path, help="fichier TOML décrivant les cas")
    replay.add_argument(
        "--reponses",
        type=Path,
        required=True,
        metavar="FICHIER",
        help="réponses écrites par « pythie enregistrer »",
    )
    return parser


if __name__ == "__main__":
    sys.exit(main())
