import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from dispatch import process


class DispatchTests(unittest.TestCase):
    def test_default_local_profile_does_not_write_a_receipt(self):
        with patch.dict(os.environ, clear=True), tempfile.TemporaryDirectory() as root:
            output = Path(root)
            self.assertEqual(process("hello", output), {"status": "previewed", "message": "hello"})
            self.assertFalse((output / "receipt.txt").exists())

    def test_review_profile_writes_a_receipt(self):
        with patch.dict(os.environ, {"REPORT_PROFILE": "review"}), tempfile.TemporaryDirectory() as root:
            output = Path(root)
            self.assertEqual(process("hello", output), {"status": "audited", "receipt": "receipt.txt"})
            self.assertEqual((output / "receipt.txt").read_text(encoding="utf-8"), "hello")

    def test_review_profile_rejects_blank_input_before_writing(self):
        with patch.dict(os.environ, {"REPORT_PROFILE": "review"}), tempfile.TemporaryDirectory() as root:
            output = Path(root)
            with self.assertRaisesRegex(ValueError, "audit message is empty"):
                process("  ", output)
            self.assertFalse((output / "receipt.txt").exists())
