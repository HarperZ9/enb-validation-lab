import unittest

from enb_validation_lab.provenance import forbidden_content_gate


class ForbiddenContentGateTests(unittest.TestCase):
    def test_clean_repo_passes(self):
        repo = {"aaa": ["shaders/original.fx"], "bbb": ["src/x.cpp"]}
        forbidden = {"zzz": "SH2 enbeffect.fx", "yyy": "KreatE preset blob"}

        result = forbidden_content_gate(repo, forbidden)

        self.assertTrue(result.ok)
        self.assertEqual(result.name, "forbidden-content")
        self.assertEqual(result.diagnostics, [])

    def test_leaked_third_party_blob_fails_naming_source_and_path(self):
        repo = {"zzz": ["shaders/leaked.fx"], "bbb": ["src/x.cpp"]}
        forbidden = {"zzz": "SH2 enbeffect.fx"}

        result = forbidden_content_gate(repo, forbidden)

        self.assertFalse(result.ok)
        joined = " ".join(result.diagnostics)
        self.assertIn("shaders/leaked.fx", joined)
        self.assertIn("SH2 enbeffect.fx", joined)

    def test_multiple_leaks_reported_deterministically(self):
        repo = {"h1": ["a"], "h2": ["b"], "ok": ["c"]}
        forbidden = {"h2": "blob2", "h1": "blob1"}

        result = forbidden_content_gate(repo, forbidden)

        self.assertFalse(result.ok)
        self.assertEqual(len(result.diagnostics), 2)
        self.assertIn("blob1", result.diagnostics[0])  # sorted by hash: h1 before h2
        self.assertIn("blob2", result.diagnostics[1])


if __name__ == "__main__":
    unittest.main()
