"""Elder/Truth shipping-disjointness gate.

The locked architecture forbids Elder and Truth from sharing any shipped
shader or asset. Sharing a *filename* across two independent products is fine;
sharing the same *bytes* is the violation. This gate compares the two products'
content-hash sets and fails on any common blob, regardless of filename.
"""

from __future__ import annotations

from collections.abc import Mapping
from collections.abc import Sequence

from .result import GateResult

GATE_NAME = "elder-truth-shipping-disjointness"


def shipping_disjointness_gate(
    elder_hashes: Mapping[str, Sequence[str]],
    truth_hashes: Mapping[str, Sequence[str]],
) -> GateResult:
    """Fail if any content hash appears in both products' shipping trees.

    Each argument maps a SHA-256 hex digest to the list of relative paths that
    carry those exact bytes in that product. The result's diagnostics name each
    shared hash together with the offending paths in each product, sorted for
    determinism.
    """

    shared = sorted(set(elder_hashes) & set(truth_hashes))
    diagnostics: list[str] = []
    for digest in shared:
        elder_paths = ", ".join(sorted(elder_hashes[digest]))
        truth_paths = ", ".join(sorted(truth_hashes[digest]))
        diagnostics.append(
            f"shared content {digest}: elder[{elder_paths}] truth[{truth_paths}]"
        )

    return GateResult(name=GATE_NAME, ok=not shared, diagnostics=diagnostics)
