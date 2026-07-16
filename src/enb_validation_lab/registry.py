"""Forbidden-content registry loader.

The registry is a JSON file of known third-party content hashes that must never
appear in a clean repository (recovered binaries, peer shaders, meshes, LUTs).
It carries only hashes and human descriptions, never the forbidden bytes, so the
registry itself is safe to keep beside the clean repos.
"""

from __future__ import annotations

import json
from pathlib import Path


def load_forbidden_registry(path: Path) -> dict[str, str]:
    """Return a mapping of lowercased SHA-256 hex to third-party source label.

    Raises ``FileNotFoundError`` if the registry is absent and ``ValueError`` if
    any entry lacks a ``sha256`` or ``source`` field.
    """

    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(path)

    document = json.loads(path.read_text(encoding="utf-8"))
    entries = document.get("entries", [])

    registry: dict[str, str] = {}
    for entry in entries:
        digest = entry.get("sha256")
        source = entry.get("source")
        if not digest or not source:
            raise ValueError(f"registry entry missing sha256 or source: {entry!r}")
        registry[digest.lower()] = source

    return registry
