import hashlib
import tempfile
import unittest
from pathlib import Path

from enb_validation_lab.hashing import hash_tree
from enb_validation_lab.hashing import sha256_file


class Sha256FileTests(unittest.TestCase):
    def test_matches_hashlib(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "a.bin"
            p.write_bytes(b"truth-and-elder")
            expected = hashlib.sha256(b"truth-and-elder").hexdigest()
            self.assertEqual(sha256_file(p), expected)


class HashTreeTests(unittest.TestCase):
    def test_groups_identical_content_under_one_hash(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "shaders").mkdir()
            (root / "shaders" / "a.fx").write_bytes(b"same")
            (root / "shaders" / "b.fx").write_bytes(b"same")
            (root / "shaders" / "c.fx").write_bytes(b"different")

            tree = hash_tree(root, ["shaders/*.fx"])

            same_hash = hashlib.sha256(b"same").hexdigest()
            self.assertEqual(sorted(tree[same_hash]), ["shaders/a.fx", "shaders/b.fx"])
            self.assertEqual(len(tree), 2)  # "same" and "different"

    def test_only_matching_patterns_included_with_posix_relpaths(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "shaders").mkdir()
            (root / "docs").mkdir()
            (root / "shaders" / "keep.fx").write_bytes(b"x")
            (root / "docs" / "skip.md").write_bytes(b"y")

            tree = hash_tree(root, ["shaders/*.fx"])

            all_paths = [p for paths in tree.values() for p in paths]
            self.assertEqual(all_paths, ["shaders/keep.fx"])  # forward slashes, filtered

    def test_missing_root_raises(self):
        with self.assertRaises(FileNotFoundError):
            hash_tree(Path("this/does/not/exist"), ["*"])


if __name__ == "__main__":
    unittest.main()
