import json
import tempfile
import unittest
from pathlib import Path

from enb_validation_lab.registry import load_forbidden_registry


class LoadForbiddenRegistryTests(unittest.TestCase):
    def _write(self, root, obj):
        p = Path(root) / "forbidden.json"
        p.write_text(json.dumps(obj), encoding="utf-8")
        return p

    def test_loads_hash_to_description_map(self):
        with tempfile.TemporaryDirectory() as d:
            p = self._write(d, {
                "entries": [
                    {"sha256": "AABB", "source": "SkyrimBridge dllplugin"},
                    {"sha256": "ccdd", "source": "SH2 enbeffect"},
                ]
            })
            reg = load_forbidden_registry(p)
            # hashes normalized to lowercase
            self.assertEqual(reg["aabb"], "SkyrimBridge dllplugin")
            self.assertEqual(reg["ccdd"], "SH2 enbeffect")
            self.assertEqual(len(reg), 2)

    def test_missing_file_raises(self):
        with self.assertRaises(FileNotFoundError):
            load_forbidden_registry(Path("nope/forbidden.json"))

    def test_malformed_entry_raises_valueerror(self):
        with tempfile.TemporaryDirectory() as d:
            p = self._write(d, {"entries": [{"source": "no hash"}]})
            with self.assertRaises(ValueError):
                load_forbidden_registry(p)

    def test_empty_registry_is_allowed(self):
        with tempfile.TemporaryDirectory() as d:
            p = self._write(d, {"entries": []})
            self.assertEqual(load_forbidden_registry(p), {})


if __name__ == "__main__":
    unittest.main()
