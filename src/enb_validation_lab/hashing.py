"""Content hashing for the file-tree gates.

``sha256_file`` streams a file so large assets (meshes, textures) never load
whole into memory. ``hash_tree`` walks a repository or package tree, keeps only
paths matching the supplied ``fnmatch`` patterns (evaluated against
forward-slash-normalized relative paths), and groups them by content hash so a
caller can feed disjointness and provenance gates directly.
"""

from __future__ import annotations

import fnmatch
import hashlib
from collections.abc import Sequence
from pathlib import Path

_CHUNK = 1 << 20  # 1 MiB


def sha256_file(path: Path, chunk_size: int = _CHUNK) -> str:
    """Return the lowercase hex SHA-256 of a file's bytes, read in chunks."""

    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(chunk_size), b""):
            digest.update(block)
    return digest.hexdigest()


def hash_tree(root: Path, patterns: Sequence[str]) -> dict[str, list[str]]:
    """Map content hash to the sorted posix relative paths carrying those bytes.

    Only files whose relative path matches at least one ``fnmatch`` pattern are
    included. Raises ``FileNotFoundError`` if ``root`` does not exist.
    """

    root = Path(root)
    if not root.exists():
        raise FileNotFoundError(root)

    tree: dict[str, list[str]] = {}
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(root).as_posix()
        if not any(fnmatch.fnmatch(relative, pattern) for pattern in patterns):
            continue
        tree.setdefault(sha256_file(path), []).append(relative)

    for paths in tree.values():
        paths.sort()
    return tree
