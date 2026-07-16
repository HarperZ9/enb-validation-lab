"""Package-manifest gate.

A shipped package may contain only allowlisted paths: the product shaders, the
locked ENB 0.504 vanilla-fallback effect, the native ``.dllplugin``, the
dependency lock, and documentation. Any file outside the allowlist fails the
gate, and an empty package is itself a failure. Matching uses ``fnmatch`` shell
patterns against forward-slash-normalized relative paths.
"""

from __future__ import annotations

import fnmatch
from collections.abc import Iterable
from collections.abc import Sequence

from .result import GateResult

GATE_NAME = "package-manifest"


def package_manifest_gate(
    paths: Iterable[str],
    allowed_patterns: Sequence[str],
) -> GateResult:
    """Fail if the package is empty or contains any non-allowlisted path."""

    entries = list(paths)
    if not entries:
        return GateResult(
            name=GATE_NAME,
            ok=False,
            diagnostics=["package is empty; a release package must contain files"],
        )

    unlisted = sorted(
        entry
        for entry in entries
        if not any(fnmatch.fnmatch(entry, pattern) for pattern in allowed_patterns)
    )
    diagnostics = [f"unlisted package entry: {entry}" for entry in unlisted]

    return GateResult(name=GATE_NAME, ok=not unlisted, diagnostics=diagnostics)
