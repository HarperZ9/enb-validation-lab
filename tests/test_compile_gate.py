import unittest

from enb_validation_lab.compile_gate import BuildStep
from enb_validation_lab.compile_gate import compile_gate


class RecordingRunner:
    """A fake step runner returning scripted exit codes and recording calls."""

    def __init__(self, codes):
        self._codes = list(codes)
        self.calls = []

    def __call__(self, command, cwd):
        self.calls.append((tuple(command), cwd))
        return self._codes.pop(0)


class CompileGateTests(unittest.TestCase):
    STEPS = [
        BuildStep("configure", ["cmake", "--preset", "vs2026-x64"]),
        BuildStep("build", ["cmake", "--build", "--preset", "vs2026-debug"]),
        BuildStep("ctest", ["ctest", "--preset", "vs2026-debug"]),
    ]

    def test_all_steps_pass(self):
        runner = RecordingRunner([0, 0, 0])
        result = compile_gate("truth", self.STEPS, "/repo/truth", runner)

        self.assertTrue(result.ok)
        self.assertEqual(result.name, "compile:truth")
        self.assertEqual(result.diagnostics, [])
        self.assertEqual(len(runner.calls), 3)
        self.assertEqual(runner.calls[0][1], "/repo/truth")  # cwd threaded through

    def test_failing_step_is_fail_closed(self):
        # build fails; ctest must NOT run.
        runner = RecordingRunner([0, 2, 0])
        result = compile_gate("truth", self.STEPS, "/repo/truth", runner)

        self.assertFalse(result.ok)
        self.assertEqual(len(runner.calls), 2)  # configure + build only
        joined = " ".join(result.diagnostics)
        self.assertIn("build", joined)
        self.assertIn("2", joined)

    def test_no_steps_is_a_failure(self):
        runner = RecordingRunner([])
        result = compile_gate("truth", [], "/repo/truth", runner)
        self.assertFalse(result.ok)


if __name__ == "__main__":
    unittest.main()
