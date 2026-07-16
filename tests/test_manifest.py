import unittest

from enb_validation_lab.manifest import package_manifest_gate


class PackageManifestGateTests(unittest.TestCase):
    ALLOW = [
        "shaders/*.fx",
        "shaders/**/*.fxh",
        "enbseries/*.fx",  # locked ENB 0.504 vanilla fallback
        "*.dllplugin",
        "*.lock",
        "docs/*.md",
    ]

    def test_only_allowlisted_paths_pass(self):
        paths = [
            "shaders/enbeffect.fx",
            "shaders/truth/TruthColorCore.fxh",
            "enbseries/enbeffect.fx",
            "TruthRuntime.dllplugin",
            "enb-upstream.lock",
            "docs/readme.md",
        ]

        result = package_manifest_gate(paths, self.ALLOW)

        self.assertTrue(result.ok)
        self.assertEqual(result.name, "package-manifest")
        self.assertEqual(result.diagnostics, [])

    def test_unlisted_file_fails(self):
        paths = ["shaders/enbeffect.fx", "secrets/token.txt", "docs/readme.md"]

        result = package_manifest_gate(paths, self.ALLOW)

        self.assertFalse(result.ok)
        joined = " ".join(result.diagnostics)
        self.assertIn("secrets/token.txt", joined)
        self.assertNotIn("shaders/enbeffect.fx", joined)

    def test_empty_package_is_a_failure(self):
        # A release package that contains nothing is not a valid package.
        result = package_manifest_gate([], self.ALLOW)
        self.assertFalse(result.ok)
        self.assertTrue(any("empty" in d.lower() for d in result.diagnostics))

    def test_all_unlisted_reported_sorted(self):
        paths = ["z.bad", "a.bad", "shaders/ok.fx"]
        result = package_manifest_gate(paths, self.ALLOW)
        self.assertFalse(result.ok)
        # unlisted findings sorted for determinism
        self.assertLess(
            " ".join(result.diagnostics).index("a.bad"),
            " ".join(result.diagnostics).index("z.bad"),
        )


if __name__ == "__main__":
    unittest.main()
