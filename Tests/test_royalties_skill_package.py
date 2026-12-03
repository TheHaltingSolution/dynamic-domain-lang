"""Checks the distribution archive against committed sources and its manifest."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from zipfile import ZipFile

from scripts import package_royalties_skill as package


class RoyaltiesSkillPackageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        scratch = tempfile.TemporaryDirectory(prefix="spl-skill-package-test-")
        cls.addClassCleanup(scratch.cleanup)
        cls.root = Path(scratch.name)
        cls.archive = cls.root / "skill.zip"
        cls.receipt = package.build(cls.archive)

    def test_committed_package_is_complete_and_reproducible(self):
        commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=package.ROOT, text=True).strip()
        reproduction = self.root / "repeat.zip"
        self.assertEqual(package.build(reproduction, revision=commit), self.receipt)
        self.assertEqual(reproduction.read_bytes(), self.archive.read_bytes())
        self.assertEqual(package.verify(self.archive, expected_sha256=self.receipt["sha256"]), self.receipt)
        self.assertEqual(self.receipt["source_commit"], commit)
        with ZipFile(self.archive) as archive:
            manifest = json.loads(archive.read(package.MANIFEST))
            self.assertTrue(package.REQUIRED <= set(manifest["files"]))
            if package.WORKFLOW_REQUIRED & manifest["files"].keys():
                self.assertTrue(package.WORKFLOW_REQUIRED <= manifest["files"].keys())
            # Compare raw Git data so a working tree copied from elsewhere
            # cannot silently substitute a source or module descriptor.
            tracked = subprocess.check_output(
                ["git", "show", f"{commit}:cases/verification-combinations/advance-recovery-module.json"],
                cwd=package.ROOT,
            )
            self.assertEqual(archive.read("cases/verification-combinations/advance-recovery-module.json"), tracked)
            self.assertEqual(set(archive.namelist()), set(manifest["files"]) | {package.MANIFEST})
        with self.assertRaises(FileExistsError):
            package.build(self.archive)

    def test_modified_payload_and_mismatched_archive_digest_are_rejected(self):
        altered = self.root / "altered.zip"
        changed = "cases/certification/aggregate-readable.spl"
        with ZipFile(self.archive) as source, ZipFile(altered, "w") as target:
            for name in source.namelist():
                payload = source.read(name)
                target.writestr(name, payload + b"\n// changed\n" if name == changed else payload)
        with self.assertRaisesRegex(ValueError, "payload differs"):
            package.verify(altered)
        with self.assertRaisesRegex(ValueError, "SHA-256 differs"):
            package.verify(altered, expected_sha256=self.receipt["sha256"])

    def test_names_that_can_escape_or_overwrite_package_files_are_rejected(self):
        for index, path in enumerate(("../outside", "SPL/main.lean", "NUL.txt", "../outside/")):
            with self.subTest(path=path):
                altered = self.root / f"invalid-{index}.zip"
                altered.write_bytes(self.archive.read_bytes())
                with ZipFile(altered, "a") as archive:
                    archive.writestr(path, b"extra entry")
                with self.assertRaisesRegex(ValueError, "package path|directory entry"):
                    package.verify(altered)
