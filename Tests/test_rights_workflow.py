"""Deterministic package functionality, independent of conversation trials."""
from copy import deepcopy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from spl_compiler import rights
from spl_compiler.codecs import DataError, exact, file_digest, read_json, write_json
from spl_compiler.lean_tools import ROOT
from spl_compiler.modules import linking_manifest, resolve_module


CASE = ROOT / "cases/verification-combinations"


class RightsWorkflowTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory(prefix="spl-rights-tests-")
        self.addCleanup(scratch.cleanup)
        self.work = Path(scratch.name)
        self.workspace = self.work / "agreement"
        self.terms = CASE / "policy.md"
        self.source = CASE / "registered-share-readable.spl"
        self.sample = CASE / "share-bindings.json"

    def cli(self, command, *args, exit_code=0):
        # Respect isolated release checkouts even with Windows embedded Python.
        launcher = ("import runpy,sys; sys.path.insert(0,'.'); "
                    "runpy.run_module('spl_compiler.rights',run_name='__main__')")
        result = subprocess.run([sys.executable, "-B", "-c", launcher, command, *map(str, args)],
                                cwd=ROOT, capture_output=True, encoding="utf-8", timeout=400)
        self.assertEqual(result.returncode, exit_code, result.stdout + result.stderr)
        return json.loads(result.stdout)

    def test_real_cli_preview_approval_certify_settle_reload_and_reject_missing_certificate(self):
        review = self.cli("review", self.workspace, self.terms, self.source)
        self.assertEqual(review["status"], "review")
        blocked = self.cli("compile", self.workspace, exit_code=1)
        self.assertEqual(blocked["diagnostics"][0]["code"], "RIGHTS_APPROVAL_REQUIRED")
        preview = self.cli("preview", self.workspace, self.sample)
        self.assertEqual(preview["status"], "preview")
        self.assertEqual(exact(preview["sample_outcome"]["emissions"]["payable"]), exact("0.02"))
        self.assertFalse((self.workspace / rights.ARTIFACT).exists())
        self.assertFalse((self.workspace / rights.APPROVAL).exists())
        self.cli("approve", self.workspace, review["review_sha256"])
        compiled = self.cli("compile", self.workspace)
        self.assertEqual(compiled["status"], "certified")
        result_dir = self.work / "result"
        result = self.cli("run", self.workspace, self.sample, result_dir)
        self.assertEqual(result["status"], "calculated")
        self.assertEqual(result["issuance_status"], "unissued")
        self.assertEqual(result["verification"]["certificate_sha256"], compiled["certificate_sha256"])
        self.assertEqual(result, self.cli("reload", result_dir))
        (self.workspace / rights.ARTIFACT / "certificate.json").unlink()
        rejected = self.cli("run", self.workspace, self.sample, result_dir, exit_code=1)
        self.assertEqual(rejected["diagnostics"][0]["code"], "VERIFICATION_CERTIFICATE_MISSING")
        self.assertEqual((rejected["emissions"], rejected["closing"]), ({}, {}))
        self.assertEqual(rejected, self.cli("reload", result_dir, exit_code=1))

    def test_review_requires_fresh_approval_if_link_or_terms_change(self):
        for name in (rights.TERMS, rights.SOURCE, rights.LINK):
            with self.subTest(name=name):
                workspace = self.work / name.removesuffix(".json").removesuffix(".md").removesuffix(".spl")
                link = self.work / "optional-link.json"
                write_json(link, {"modules": [], "imports": []})
                review = rights.review(workspace, self.terms, self.source, link=link)
                with self.assertRaisesRegex(DataError, "exact review"):
                    rights.approve(workspace, "0" * 64)
                rights.approve(workspace, review["review_sha256"])
                changed = workspace / name
                changed.write_bytes(changed.read_bytes() + b"\n")
                with self.assertRaisesRegex(DataError, "new review"):
                    rights.compile_approved(workspace)
                self.assertFalse((workspace / rights.ARTIFACT).exists())

    def test_bad_source_after_approval_cannot_release_candidate(self):
        source = self.work / "invalid.spl"
        source.write_text("schedule unfinished {", encoding="utf-8")
        review = rights.review(self.workspace, self.terms, source)
        rights.approve(self.workspace, review["review_sha256"])
        result = self.cli("compile", self.workspace, exit_code=1)
        self.assertEqual(result["diagnostics"][0]["stage"], "source")
        self.assertEqual(result["diagnostics"][0]["pointer"], str(self.workspace / rights.SOURCE))
        self.assertFalse((self.workspace / rights.ARTIFACT).exists())

    def test_linked_series_resumes_only_with_verified_opening_state(self):
        resolved = resolve_module(read_json(CASE / "reference.json"), ROOT)
        link = self.work / "link.json"
        write_json(link, linking_manifest(resolved))
        review = rights.review(self.workspace, self.terms, resolved.source_path, link=link, mode="series")
        rights.approve(self.workspace, review["review_sha256"])
        rights.compile_approved(self.workspace)
        sample = read_json(CASE / "advance-recovery-bindings.json")
        first = self.work / "first.json"
        write_json(first, {**sample, "periods": sample["periods"][:1]})
        previous_dir = self.work / "first-result"
        prior = rights.run(self.workspace, first, previous_dir)
        self.assertEqual(prior, rights.reload(previous_dir))
        ledger = deepcopy(prior["closing"]["ledger"])
        ledger["balance"] = {"currency": "USD", "value": "0.08"}
        follow = self.work / "follow.json"
        result_dir = self.work / "follow-result"
        wrong = deepcopy(ledger)
        wrong["balance"]["value"] = "0.09"
        write_json(follow, {"periods": sample["periods"][1:2], "openings": {"ledger": wrong}})
        denied = rights.run(self.workspace, follow, result_dir, predecessor=previous_dir)
        self.assertEqual(denied["diagnostics"][0]["code"], "RIGHTS_PREDECESSOR_STATE")
        write_json(follow, {"periods": sample["periods"][1:2], "openings": {"ledger": ledger}})
        result = rights.run(self.workspace, follow, result_dir, predecessor=previous_dir)
        self.assertEqual(result["status"], "calculated")
        self.assertEqual(exact(result["periods"][0]["emissions"]["pool"]["payable"]), exact("0.06"))

    @unittest.skipUnless(os.name == "nt", "The pinned native build path uses Windows Lake")
    def test_windows_native_release_can_skip_preview_and_checks_the_executable(self):
        review = rights.review(self.workspace, self.terms, self.source)
        rights.approve(self.workspace, review["review_sha256"])
        release = rights.compile_approved(self.workspace, native=True)
        executable = Path(release["artifact"]) / "Settlement.exe"
        self.assertEqual(file_digest(executable), release["executable_sha256"])
        output = self.work / "native-output"
        result = rights.run(self.workspace, self.sample, output)
        self.assertEqual(result["status"], "calculated", result)
        self.assertEqual(result["verification"]["execution"], "pinned-native")
        self.assertEqual(result["verification"]["executable_sha256"], release["executable_sha256"])
        with executable.open("ab") as stream:
            stream.write(b"changed")
        blocked = rights.run(self.workspace, self.sample, output)
        self.assertEqual(blocked["diagnostics"][0]["code"], "RIGHTS_NATIVE_RELEASE_MISMATCH")
        self.assertEqual(rights.reload(output), blocked)
