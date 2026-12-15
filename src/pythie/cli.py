"""Ligne de commande de Pythie."""

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from pythie.model import ModelError, ReplayModel
from pythie.report import render_text
from pythie.runner import run
from pythie.suite import SuiteError, load_suite

# Une CI doit distinguer « le prompt a régressé » de « Pythie n'a pas pu s'exécuter ».
EXIT_OK = 0
EXIT_FAILURES = 1
EXIT_ERROR = 2


def main(argv: Sequence[str] | None = None) -> int:
    """Point d'entrée : renvoie le code de sortie."""
    parser = argparse.ArgumentParser(
        prog="pythie",
        description="Vérifie les réponses d'un modèle sur une suite de cas.",
        epilog="Codes de sortie : 0 tous les cas réussis, 1 au moins un échec, 2 suite ou "
        "réponses illisibles.",
    )
    parser.add_argument("suite", type=Path, help="fichier TOML décrivant les cas")
    parser.add_argument(
        "--reponses",
        type=Path,
        required=True,
        metavar="FICHIER",
        help="réponses enregistrées, en JSON {identifiant du cas: réponse}",
    )
    args = parser.parse_args(argv)

    try:
        cases = load_suite(args.suite)
        model = ReplayModel.from_file(args.reponses)
    except (SuiteError, ModelError) as error:
        print(f"pythie : {error}", file=sys.stderr)
        return EXIT_ERROR

    results = run(cases, model)
    sys.stdout.write(render_text(results))
    return EXIT_OK if all(result.passed for result in results) else EXIT_FAILURES


if __name__ == "__main__":
    sys.exit(main())
