import hashlib
import tempfile
import unittest
from pathlib import Path

from enb_validation_lab.orchestrator import run_content_gates


class RunContentGatesTests(unittest.TestCase):
    def _mk(self, root, rel, data):
        p = Path(root) / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)

    def test_clean_products_all_pass(self):
        with tempfile.TemporaryDirectory() as e, tempfile.TemporaryDirectory() as t:
            elder, truth = Path(e), Path(t)
            self._mk(elder, "native/shaders/a.fxh", b"elder original")
            self._mk(truth, "shaders/b.fxh", b"truth original")
            forbidden = {hashlib.sha256(b"peer blob").hexdigest(): "SH2"}

            report = run_content_gates(
                elder, ["native/shaders/**"], truth, ["shaders/**"], forbidden
            )

            self.assertTrue(report.ok)
            names = {r.name for r in report.results}
            self.assertIn("elder-truth-shipping-disjointness", names)
            provenance = [r for r in report.results if r.name.startswith("forbidden-content")]
            self.assertEqual(len(provenance), 2)  # one per product, labelled
            self.assertEqual({r.name for r in provenance},
                             {"forbidden-content:elder", "forbidden-content:truth"})

    def test_shared_shader_byte_fails_overall(self):
        with tempfile.TemporaryDirectory() as e, tempfile.TemporaryDirectory() as t:
            elder, truth = Path(e), Path(t)
            self._mk(elder, "native/shaders/a.fxh", b"identical bytes")
            self._mk(truth, "shaders/b.fxh", b"identical bytes")

            report = run_content_gates(elder, ["native/shaders/**"], truth, ["shaders/**"], {})

            self.assertFalse(report.ok)

    def test_leaked_forbidden_blob_fails_overall(self):
        with tempfile.TemporaryDirectory() as e, tempfile.TemporaryDirectory() as t:
            elder, truth = Path(e), Path(t)
            blob = b"peer blob"
            self._mk(elder, "native/shaders/a.fxh", b"elder original")
            self._mk(truth, "shaders/leak.fxh", blob)
            forbidden = {hashlib.sha256(blob).hexdigest(): "SH2 enbeffect"}

            report = run_content_gates(
                elder, ["native/shaders/**"], truth, ["shaders/**"], forbidden
            )

            self.assertFalse(report.ok)


if __name__ == "__main__":
    unittest.main()
