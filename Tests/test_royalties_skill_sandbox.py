"""Deterministic setup checks for the deferred conversation trials."""

from hashlib import sha256
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from validation.royalties_skill.prepare import PROFILES, SKILL, prepare


def git(directory: Path, *args: str) -> str:
    return subprocess.check_output(
        ["git", "-C", str(directory), *args], text=True, encoding="utf-8"
    ).strip()


class RoyaltiesSkillSandboxTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory(prefix="spl-role-")
        self.addCleanup(scratch.cleanup)
        self.scratch = Path(scratch.name)
        self.source = self.scratch / "source"
        self.source.mkdir()
        git(self.source, "init", "--quiet")
        skill = self.source / SKILL
        skill.parent.mkdir(parents=True)
        skill.write_text("# committed skill\n", encoding="utf-8")
        git(self.source, "add", "--", SKILL.as_posix())
        git(self.source, "-c", "user.name=Sandbox", "-c", "user.email=sandbox@example.invalid",
            "-c", "commit.gpgsign=false", "commit", "--quiet", "-m", "Pinned skill")
        self.commit = git(self.source, "rev-parse", "HEAD")

    def test_all_profiles_prepare_pinned_checkout_and_separate_role_material(self):
        (self.source / SKILL).write_text("# local experiment\n", encoding="utf-8")
        for profile in PROFILES:
            with self.subTest(profile=profile):
                output = self.scratch / profile
                receipt = prepare(profile, output, repository=self.source, ref=self.commit)
                checkout = output / receipt["checkout"]
                self.addCleanup(git, self.source, "worktree", "remove", "--", str(checkout))
                self.assertEqual(receipt["source_commit"], git(checkout, "rev-parse", "HEAD"))
                self.assertEqual(git(checkout, "branch", "--show-current"), "")
                self.assertEqual((output / receipt["skill"]).read_text(encoding="utf-8"), "# committed skill\n")
                self.assertEqual(json.loads((output / "sandbox.json").read_bytes()), receipt)
                self.assertEqual(list((output / receipt["shared"]).iterdir()), [])
                self.assertEqual((output / receipt["transcript"]).read_bytes(), b"")
                for field in ("participant_prompt", "review_rubric"):
                    text = (output / receipt[field]).read_bytes()
                    self.assertTrue(text)
                    self.assertEqual(sha256(text).hexdigest(), receipt[f"{field}_sha256"])
        self.assertEqual((self.source / SKILL).read_text(encoding="utf-8"), "# local experiment\n")

    def test_existing_output_and_tracked_checkout_paths_are_refused(self):
        existing = self.scratch / "existing"
        existing.mkdir()
        sentinel = existing / "preserve.txt"
        sentinel.write_bytes(b"old trial")
        with self.assertRaises(FileExistsError):
            prepare("intake", existing, repository=self.source)
        self.assertEqual(sentinel.read_bytes(), b"old trial")
        self.assertEqual(list(existing.iterdir()), [sentinel])
        tracked_path = self.source / "candidate"
        with self.assertRaisesRegex(ValueError, "outside the checkout"):
            prepare("intake", tracked_path, repository=self.source)
        self.assertFalse(tracked_path.exists())
