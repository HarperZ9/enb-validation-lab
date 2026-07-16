import hashlib
import tempfile
import unittest
from pathlib import Path

from enb_validation_lab.cli import provenance_scan_tree


class ProvenanceScanTreeTests(unittest.TestCase):
    def _seed(self, root, name, data):
        (root / name).write_bytes(data)

    def test_clean_tree_passes(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._seed(root, "own.fx", b"original truth work")
            forbidden = {hashlib.sha256(b"third party blob").hexdigest(): "SH2 enbeffect"}

            result = provenance_scan_tree(root, ["*.fx"], forbidden)

            self.assertTrue(result.ok)

    def test_leaked_blob_fails_naming_source(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            blob = b"third party blob"
            self._seed(root, "leaked.fx", blob)
            forbidden = {hashlib.sha256(blob).hexdigest(): "SH2 enbeffect"}

            result = provenance_scan_tree(root, ["*.fx"], forbidden)

            self.assertFalse(result.ok)
            self.assertIn("SH2 enbeffect", " ".join(result.diagnostics))
            self.assertIn("leaked.fx", " ".join(result.diagnostics))


if __name__ == "__main__":
    unittest.main()
