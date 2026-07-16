import unittest

from enb_validation_lab.disjointness import shipping_disjointness_gate


class ShippingDisjointnessGateTests(unittest.TestCase):
    def test_disjoint_products_pass(self):
        elder = {"aaa": ["elder/shaders/a.fx"], "bbb": ["elder/shaders/b.fxh"]}
        truth = {"ccc": ["truth/shaders/c.fx"], "ddd": ["truth/shaders/d.fxh"]}

        result = shipping_disjointness_gate(elder, truth)

        self.assertTrue(result.ok)
        self.assertEqual(result.name, "elder-truth-shipping-disjointness")
        self.assertEqual(result.diagnostics, [])

    def test_shared_content_blob_fails_with_both_paths(self):
        # Same bytes (same sha256) shipped by both products is the exact
        # violation the locked design forbids, even under different filenames.
        elder = {"shared": ["elder/shaders/sky.fx"], "eonly": ["elder/x.fxh"]}
        truth = {"shared": ["truth/shaders/atmosphere.fx"], "tonly": ["truth/y.fxh"]}

        result = shipping_disjointness_gate(elder, truth)

        self.assertFalse(result.ok)
        joined = " ".join(result.diagnostics)
        self.assertIn("shared", joined)
        self.assertIn("elder/shaders/sky.fx", joined)
        self.assertIn("truth/shaders/atmosphere.fx", joined)

    def test_diagnostics_are_deterministic(self):
        elder = {"h2": ["e2"], "h1": ["e1"]}
        truth = {"h2": ["t2"], "h1": ["t1"]}

        first = shipping_disjointness_gate(elder, truth).diagnostics
        second = shipping_disjointness_gate(elder, truth).diagnostics

        self.assertEqual(first, second)
        self.assertEqual(len(first), 2)  # one per shared hash


if __name__ == "__main__":
    unittest.main()
