"""Mise en forme du résultat d'une exécution."""

from collections.abc import Sequence

from pythie.runner import CaseResult


def render_text(results: Sequence[CaseResult]) -> str:
    """Rend un cas par ligne, les raisons d'échec en retrait, puis le bilan."""
    lines: list[str] = []
    for result in results:
        lines.append(f"{'✓' if result.passed else '✗'} {result.case_id}")
        lines.extend(f"    {failure}" for failure in result.failures)
    passed = sum(result.passed for result in results)
    lines.append("")
    lines.append(f"{passed}/{len(results)} cas réussis.")
    return "\n".join(lines) + "\n"
