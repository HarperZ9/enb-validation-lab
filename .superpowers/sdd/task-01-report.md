# Task 01 — content-gate harness (RED/GREEN)

Date: 2026-07-15. Method: strict test-driven development (unittest, zero deps).

## Scope

Create the 4th repository in the locked architecture: a neutral gate harness
that validates Elder and Truth against the release gates. No product code,
shaders, or assets; no runtime dependency from either product.

## RED → GREEN sequence

Each module's test was written first and observed failing (missing module),
then implemented to pass. Full suite: **19 tests, all green.**

| Module | Behavior | RED observed | GREEN |
|---|---|---|---|
| `disjointness` | Elder/Truth share no shipped content hash | `ModuleNotFoundError: enb_validation_lab.disjointness` | 3 tests pass |
| `provenance` | no forbidden third-party blob in a clean repo | import failure | 3 tests pass |
| `manifest` | package holds only allowlisted paths; empty fails | import failure | 4 tests pass |
| `hashing` | streamed SHA-256; tree grouped by content, posix relpaths, filtered | import failure | 4 tests pass |
| `compile_gate` | ordered steps, fail-closed at first nonzero, injected runner | import failure | 3 tests pass |
| `cli` | compose hash_tree + disjointness over two real trees | import failure | 2 tests pass |

## Acceptance against the real products

Ran the disjointness gate against the actual product shader trees:

```
python -m enb_validation_lab disjointness \
  --elder-root .../elder-enb --elder-glob "native/shaders/**" \
  --truth-root .../truth-enb --truth-glob "shaders/**"
[PASS] elder-truth-shipping-disjointness   (exit 0)
```

Elder ships 3 shader files (`native/shaders/`), Truth ships 14
(`shaders/`), and they share zero content bytes — the locked design's headline
disjointness requirement, now enforced by an automated, tested gate.

## Not yet built (next tasks)

- `provenance` CLI wiring against a real forbidden-hash registry sourced from
  protected storage (the gate logic and tests exist; the registry loader does not).
- `manifest` CLI wiring to read a built package's file list.
- `compile` CLI runner that shells out to CMake/CTest for both products.
