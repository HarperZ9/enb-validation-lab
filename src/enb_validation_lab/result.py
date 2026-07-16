"""Shared result type for every validation gate.

A gate never raises for an ordinary policy failure; it returns a structured
``GateResult`` so a caller can aggregate every gate and report all failures at
once. Exceptions are reserved for missing inputs and I/O faults.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class GateResult:
    """The outcome of one validation gate.

    ``ok`` is the pass/fail verdict. ``diagnostics`` is an ordered, deterministic
    list of human-readable findings; it is empty on a clean pass.
    """

    name: str
    ok: bool
    diagnostics: list[str] = field(default_factory=list)
