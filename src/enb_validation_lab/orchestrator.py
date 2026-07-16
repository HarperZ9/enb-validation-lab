"""Run every content gate across both products in one pass.

Aggregates the shipping-disjointness gate and a per-product forbidden-content
gate into a single release-readiness report. ``ok`` is the conjunction of every
gate, so one command answers "are both products content-clean against each
other and against the forbidden registry".
"""

from __future__ import annotations

from collections.abc import Mapping
from collections.abc import Sequence
from dataclasses import dataclass
from dataclasses import field
from pathlib import Path

from .cli import provenance_scan_tree
from .disjointness import shipping_disjointness_gate
from .hashing import hash_tree
from .result import GateResult


@dataclass(frozen=True)
class ContentGateReport:
    ok: bool
    results: list[GateResult] = field(default_factory=list)


def run_content_gates(
    elder_root: Path,
    elder_patterns: Sequence[str],
    truth_root: Path,
    truth_patterns: Sequence[str],
    forbidden: Mapping[str, str],
) -> ContentGateReport:
    """Disjointness across the two products, plus provenance per product."""

    elder_hashes = hash_tree(elder_root, elder_patterns)
    truth_hashes = hash_tree(truth_root, truth_patterns)

    results = [
        shipping_disjointness_gate(elder_hashes, truth_hashes),
        _labelled(provenance_scan_tree(elder_root, elder_patterns, forbidden), "elder"),
        _labelled(provenance_scan_tree(truth_root, truth_patterns, forbidden), "truth"),
    ]
    return ContentGateReport(ok=all(r.ok for r in results), results=results)


def _labelled(result: GateResult, product: str) -> GateResult:
    return GateResult(
        name=f"{result.name}:{product}",
        ok=result.ok,
        diagnostics=result.diagnostics,
    )
