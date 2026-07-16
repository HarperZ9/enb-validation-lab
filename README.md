# ENB validation lab

A neutral, zero-dependency gate harness that checks the Elder ENB and Truth ENB
products against the locked release gates. It is a separate tool: it ships no
shader, asset, or product code, and neither product depends on it at runtime.

The lab makes the "both products are complete" claim reproducible instead of
asserted. Each gate returns a structured pass/fail verdict with deterministic
diagnostics, so a whole run reports every failure at once.

## Gates

| Gate | What it proves |
|---|---|
| `elder-truth-shipping-disjointness` | Elder and Truth ship no common shader/asset **bytes**. Shared filenames are fine; shared content is the violation. |
| `forbidden-content` | No third-party blob (recovered under protected research storage) leaked into a clean repository, checked by content hash so a rename cannot hide it. |
| `package-manifest` | A release package contains only allowlisted paths (product shaders, the locked ENB 0.504 vanilla fallback, the native plugin, the dependency lock, docs). An empty package fails. |
| `compile:<product>` | Configure, build, and test run in order and fail closed at the first nonzero step, so a failed build never reports a stale-passing test run. |

Content hashing is SHA-256, streamed so large meshes and textures never load
whole into memory. Every gate's diagnostics are sorted for byte-for-byte
reproducible reports.

## Run the content gates

```bash
python -m enb_validation_lab disjointness \
  --elder-root <elder-root> --elder-glob "native/shaders/**" \
  --truth-root <truth-root> --truth-glob "shaders/**"
```

Exit code is `0` on pass, `1` on gate failure.

## Test

Standard-library runner, no dependencies:

```bash
PYTHONPATH=src python -m unittest discover -s tests -p "test_*.py"
```

## Boundary

The lab reads working trees and hashes bytes. It never ships third-party
content and never copies protected material into a product. The
`forbidden-content` gate is the automated enforcement of that boundary: it is
given only content hashes and source descriptions, never the forbidden bytes
themselves.

## License

No license has been selected. `LICENSE` is a placeholder and grants no rights.
