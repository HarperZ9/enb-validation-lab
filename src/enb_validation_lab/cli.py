"""Command-line entry point for the ENB validation lab.

Today it wires the content-tree gates against two product trees. The compile
gate is driven separately by CI because it launches native builds; this CLI
covers the fast, deterministic content gates (disjointness, provenance,
manifest) that can run against any working tree.

Run:

    python -m enb_validation_lab disjointness \
        --elder-root C:/dev/elder-enb --elder-glob "native/shaders/**" \
        --truth-root C:/dev/truth-enb --truth-glob "shaders/**"
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from collections.abc import Mapping

from .disjointness import shipping_disjointness_gate
from .hashing import hash_tree
from .provenance import forbidden_content_gate
from .registry import load_forbidden_registry
from .result import GateResult


def disjointness_between_trees(
    elder_root: Path,
    elder_patterns: Sequence[str],
    truth_root: Path,
    truth_patterns: Sequence[str],
) -> GateResult:
    """Hash both product trees and run the shipping-disjointness gate."""

    elder_hashes = hash_tree(elder_root, elder_patterns)
    truth_hashes = hash_tree(truth_root, truth_patterns)
    return shipping_disjointness_gate(elder_hashes, truth_hashes)


def provenance_scan_tree(
    repo_root: Path,
    patterns: Sequence[str],
    forbidden: Mapping[str, str],
) -> GateResult:
    """Hash a repository tree and run the forbidden-content gate against it."""

    repo_hashes = hash_tree(repo_root, patterns)
    return forbidden_content_gate(repo_hashes, forbidden)


def manifest_scan_dir(package_root: Path, allowed_patterns: Sequence[str]) -> GateResult:
    """List a package directory's files and run the package-manifest gate."""

    from .manifest import package_manifest_gate

    package_root = Path(package_root)
    if not package_root.exists():
        raise FileNotFoundError(package_root)
    paths = [
        p.relative_to(package_root).as_posix()
        for p in sorted(package_root.rglob("*"))
        if p.is_file()
    ]
    return package_manifest_gate(paths, allowed_patterns)


def subprocess_runner(command: Sequence[str], cwd: str) -> int:
    """Real step runner for the compile gate: run a command, return its code."""

    import subprocess

    completed = subprocess.run(list(command), cwd=cwd, check=False)
    return completed.returncode


def _print_result(result: GateResult) -> None:
    verdict = "PASS" if result.ok else "FAIL"
    print(f"[{verdict}] {result.name}")
    for diagnostic in result.diagnostics:
        print(f"  - {diagnostic}")


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="enb-validation-lab")
    sub = parser.add_subparsers(dest="gate", required=True)

    dj = sub.add_parser("disjointness", help="Elder/Truth shipping disjointness")
    dj.add_argument("--elder-root", required=True, type=Path)
    dj.add_argument("--elder-glob", required=True, action="append", dest="elder_globs")
    dj.add_argument("--truth-root", required=True, type=Path)
    dj.add_argument("--truth-glob", required=True, action="append", dest="truth_globs")

    pv = sub.add_parser("provenance", help="no forbidden third-party blob in a repo")
    pv.add_argument("--repo-root", required=True, type=Path)
    pv.add_argument("--glob", required=True, action="append", dest="globs")
    pv.add_argument("--registry", required=True, type=Path)

    al = sub.add_parser("all", help="every content gate across both products")
    al.add_argument("--elder-root", required=True, type=Path)
    al.add_argument("--elder-glob", required=True, action="append", dest="elder_globs")
    al.add_argument("--truth-root", required=True, type=Path)
    al.add_argument("--truth-glob", required=True, action="append", dest="truth_globs")
    al.add_argument("--registry", required=True, type=Path)

    mf = sub.add_parser("manifest", help="a package holds only allowlisted paths")
    mf.add_argument("--package-root", required=True, type=Path)
    mf.add_argument("--allow", required=True, action="append", dest="allow")

    cp = sub.add_parser("compile", help="configure/build/test steps, fail-closed")
    cp.add_argument("--product", required=True)
    cp.add_argument("--cwd", required=True)
    cp.add_argument("--steps", required=True, type=Path,
                    help="JSON: [{\"name\":..., \"command\":[...]}, ...]")

    args = parser.parse_args(argv)

    if args.gate == "disjointness":
        result = disjointness_between_trees(
            args.elder_root, args.elder_globs, args.truth_root, args.truth_globs
        )
        _print_result(result)
        return 0 if result.ok else 1

    if args.gate == "provenance":
        forbidden = load_forbidden_registry(args.registry)
        result = provenance_scan_tree(args.repo_root, args.globs, forbidden)
        _print_result(result)
        return 0 if result.ok else 1

    if args.gate == "all":
        from .orchestrator import run_content_gates

        forbidden = load_forbidden_registry(args.registry)
        report = run_content_gates(
            args.elder_root, args.elder_globs,
            args.truth_root, args.truth_globs, forbidden,
        )
        for result in report.results:
            _print_result(result)
        print(f"\n[{'PASS' if report.ok else 'FAIL'}] content-gates (all)")
        return 0 if report.ok else 1

    if args.gate == "manifest":
        result = manifest_scan_dir(args.package_root, args.allow)
        _print_result(result)
        return 0 if result.ok else 1

    if args.gate == "compile":
        import json

        from .compile_gate import BuildStep
        from .compile_gate import compile_gate

        raw = json.loads(args.steps.read_text(encoding="utf-8"))
        steps = [BuildStep(s["name"], s["command"]) for s in raw]
        result = compile_gate(args.product, steps, args.cwd, subprocess_runner)
        _print_result(result)
        return 0 if result.ok else 1

    parser.error(f"unknown gate {args.gate!r}")
    return 2  # unreachable; argparse exits


if __name__ == "__main__":
    sys.exit(main())
