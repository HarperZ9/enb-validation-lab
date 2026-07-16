import tempfile
import unittest
from pathlib import Path

from enb_validation_lab.cli import disjointness_between_trees


class DisjointnessBetweenTreesTests(unittest.TestCase):
    def _make(self, root, name, data):
        (root / "shaders").mkdir(exist_ok=True)
        (root / "shaders" / name).write_bytes(data)

    def test_disjoint_real_trees_pass(self):
        with tempfile.TemporaryDirectory() as e, tempfile.TemporaryDirectory() as t:
            elder, truth = Path(e), Path(t)
            self._make(elder, "elder.fx", b"elder-bytes")
            self._make(truth, "truth.fx", b"truth-bytes")

            result = disjointness_between_trees(
                elder, ["shaders/*.fx"], truth, ["shaders/*.fx"]
            )

            self.assertTrue(result.ok)

    def test_shared_blob_between_real_trees_fails(self):
        with tempfile.TemporaryDirectory() as e, tempfile.TemporaryDirectory() as t:
            elder, truth = Path(e), Path(t)
            self._make(elder, "a.fx", b"identical")
            self._make(truth, "b.fx", b"identical")

            result = disjointness_between_trees(
                elder, ["shaders/*.fx"], truth, ["shaders/*.fx"]
            )

            self.assertFalse(result.ok)
            self.assertIn("shaders/a.fx", " ".join(result.diagnostics))
            self.assertIn("shaders/b.fx", " ".join(result.diagnostics))


if __name__ == "__main__":
    unittest.main()
