import tempfile
import unittest
from pathlib import Path

from enb_validation_lab.cli import manifest_scan_dir


class ManifestScanDirTests(unittest.TestCase):
    ALLOW = ["shaders/*.fx", "shaders/**/*.fxh", "*.dllplugin", "*.lock", "docs/*.md"]

    def _mk(self, root, rel, data=b"x"):
        p = Path(root) / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)

    def test_allowlisted_package_passes(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._mk(root, "shaders/enbeffect.fx")
            self._mk(root, "shaders/truth/Core.fxh")
            self._mk(root, "Runtime.dllplugin")
            self._mk(root, "docs/readme.md")

            result = manifest_scan_dir(root, self.ALLOW)

            self.assertTrue(result.ok)
            self.assertEqual(result.diagnostics, [])

    def test_unlisted_file_in_package_fails(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._mk(root, "shaders/enbeffect.fx")
            self._mk(root, "secrets/token.txt")

            result = manifest_scan_dir(root, self.ALLOW)

            self.assertFalse(result.ok)
            self.assertIn("secrets/token.txt", " ".join(result.diagnostics))

    def test_empty_dir_fails(self):
        with tempfile.TemporaryDirectory() as d:
            result = manifest_scan_dir(Path(d), self.ALLOW)
            self.assertFalse(result.ok)


if __name__ == "__main__":
    unittest.main()
