"""Tests for the installable theme archive."""
import hashlib
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from scripts.build import ROOT, build, validate


class BuildTests(unittest.TestCase):
    def test_release_archive(self):
        version, files = validate(ROOT)
        with tempfile.TemporaryDirectory() as tmp:
            archive = build(ROOT, Path(tmp), f"v{version}")
            self.assertEqual(archive.name, f"freshrss-obsidian-v{version}.zip")
            with ZipFile(archive) as bundle:
                self.assertIsNone(bundle.testzip())
                self.assertEqual(
                    bundle.namelist(), [p.relative_to(ROOT).as_posix() for p in files]
                )
                for path in files:
                    self.assertEqual(
                        bundle.read(path.relative_to(ROOT).as_posix()), path.read_bytes()
                    )
            checksum = archive.with_suffix(".zip.sha256").read_text()
            self.assertEqual(
                checksum, f"{hashlib.sha256(archive.read_bytes()).hexdigest()}  {archive.name}\n"
            )

    def test_reproducible_archive(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)
            first = build(ROOT, output / "first")
            second = build(ROOT, output / "second")
            self.assertEqual(first.read_bytes(), second.read_bytes())

    def test_wrong_version_tag_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "does not match"):
            validate(ROOT, "v999.999.999")


if __name__ == "__main__":
    unittest.main()
