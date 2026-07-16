"""Compile gate: configure, build, and test a product, fail-closed.

The runner is injected so the decision logic is unit-testable without launching
a multi-minute native build. In production the CLI passes a runner that shells
out to CMake/CTest; a test passes a fake that returns scripted exit codes.

Steps run in order and stop at the first nonzero exit code, so a failed build
never reports a stale-passing test run. An empty step list is itself a failure.
"""

from __future__ import annotations

from collections.abc import Callable
from collections.abc import Sequence
from dataclasses import dataclass

from .result import GateResult

# A runner takes (command, cwd) and returns the process exit code.
Runner = Callable[[Sequence[str], str], int]


@dataclass(frozen=True)
class BuildStep:
    """One named command in a build pipeline."""

    name: str
    command: Sequence[str]


def compile_gate(
    product: str,
    steps: Sequence[BuildStep],
    cwd: str,
    runner: Runner,
) -> GateResult:
    """Run each step in ``cwd`` until one fails; report the first failure."""

    name = f"compile:{product}"
    if not steps:
        return GateResult(
            name=name,
            ok=False,
            diagnostics=["no build steps supplied"],
        )

    for step in steps:
        code = runner(step.command, cwd)
        if code != 0:
            return GateResult(
                name=name,
                ok=False,
                diagnostics=[f"step '{step.name}' failed with exit code {code}"],
            )

    return GateResult(name=name, ok=True, diagnostics=[])
