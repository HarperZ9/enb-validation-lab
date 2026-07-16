"""Forbidden-content (provenance) gate.

The clean repositories must never ship a third-party binary, shader, mesh,
texture, or LUT recovered under protected research storage. This gate takes a
registry of forbidden content hashes (each mapped to a human description of the
third-party source) and fails if any of those exact blobs appears in a clean
repository's content-hash set.

Hashing bytes, not filenames, is what makes the check robust: a renamed or
re-pathed copy of a forbidden blob still fails.
"""

from __future__ import annotations

from collections.abc import Mapping
from collections.abc import Sequence

from .result import GateResult

GATE_NAME = "forbidden-content"


def forbidden_content_gate(
    repo_hashes: Mapping[str, Sequence[str]],
    forbidden_hashes: Mapping[str, str],
) -> GateResult:
    """Fail if any forbidden content hash appears in the repository.

    ``repo_hashes`` maps a SHA-256 hex digest to the repo-relative paths that
    carry those bytes. ``forbidden_hashes`` maps a SHA-256 hex digest to a
    description of the third-party source it identifies. Diagnostics name every
    leaked path and its forbidden source, sorted by hash for determinism.
    """

    leaked = sorted(set(repo_hashes) & set(forbidden_hashes))
    diagnostics: list[str] = []
    for digest in leaked:
        paths = ", ".join(sorted(repo_hashes[digest]))
        source = forbidden_hashes[digest]
        diagnostics.append(
            f"forbidden content {digest} ({source}) present at: {paths}"
        )

    return GateResult(name=GATE_NAME, ok=not leaked, diagnostics=diagnostics)
