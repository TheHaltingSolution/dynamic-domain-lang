"""Reviewed-agreement workflow for the Rights and Royalties Management Agent."""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import tempfile

from . import verification
from .artifacts import ArtifactPublication, PublicationError, _atomic_bytes, load_completed_result
from .codecs import DataError, canonical, digest, fail, file_digest, loads, write_json
from .evaluator import decode_value
from .model import SPLException
from .modules import _decode_output
from .source_verification import check_source


PROFILE = "spl-rights-workspace/1"
RESULT = "spl-rights-result/1"
TERMS = "terms.md"
SOURCE = "schedule.spl"
LINK = "link.json"
REVIEW = "review.json"
APPROVAL = "approval.json"
ARTIFACT = "artifact"
RELEASE = "release.json"


def _load(path):
    return loads(verification._read(path))


def _review_record(payloads, mode):
    return {"profile": PROFILE, "mode": mode,
            "files": {name: sha256(payload).hexdigest() for name, payload in payloads.items()}}


def review(workspace, terms, source, *, link=None, mode="single"):
    """Stage the terms, exact authored SPL, and resolved link manifest for review."""
    if mode not in ("single", "series"):
        fail("RIGHTS_MODE", "Choose single or series settlement")
    paths = {TERMS: terms, SOURCE: source}
    if link is not None:
        paths[LINK] = link
    payloads = {name: verification._read(path) for name, path in paths.items()}
    for name in (TERMS, SOURCE):
        if not payloads[name].decode("utf-8").strip():
            fail("RIGHTS_EMPTY_DRAFT", f"Supply content for {name}")
    record = _review_record(payloads, mode)
    workspace = Path(workspace)
    if workspace.exists() or workspace.is_symlink():
        fail("RIGHTS_WORKSPACE_EXISTS", "Use a new workspace for this review")
    workspace.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".spl-rights-", dir=workspace.parent) as temporary:
        staged = Path(temporary) / "review"
        staged.mkdir()
        for name, payload in payloads.items():
            (staged / name).write_bytes(payload)
        write_json(staged / REVIEW, record)
        os.rename(staged, workspace)
    return {"status": "review", "workspace": str(workspace), "review_sha256": digest(record), **record}


def _read_review(workspace):
    try:
        record = _load(workspace / REVIEW)
    except FileNotFoundError:
        fail("RIGHTS_REVIEW_REQUIRED", "Create a reviewed snapshot first")
    required = {TERMS, SOURCE}
    if (type(record) is not dict or record.get("profile") != PROFILE or record.get("mode") not in ("single", "series")
            or type(record.get("files")) is not dict or set(record["files"]) not in (required, required | {LINK})):
        fail("RIGHTS_REVIEW_INVALID", "Review does not identify the expected agreement and source files")
    try:
        payloads = {name: verification._read(workspace / name) for name in record["files"]}
    except FileNotFoundError:
        fail("RIGHTS_REVIEW_CHANGED", "A reviewed file is missing")
    if record != _review_record(payloads, record["mode"]) or (LINK not in payloads and (workspace / LINK).exists()):
        fail("RIGHTS_REVIEW_CHANGED", "Create a new review for the changed agreement, source, or policies")
    return record, payloads


def _certify(work, workspace, record, payloads):
    source = work / SOURCE
    source.write_bytes(payloads[SOURCE])
    labels = {source: workspace / SOURCE}
    link = None
    if LINK in payloads:
        link = work / LINK
        link.write_bytes(payloads[LINK])
        labels[link] = workspace / LINK
    bundle = work / ARTIFACT
    return bundle, verification.certify(source, bundle, link=link, mode=record["mode"], diagnostic_paths=labels)


def preview(workspace, bindings):
    workspace = Path(workspace)
    record, payloads = _read_review(workspace)
    with tempfile.TemporaryDirectory(prefix="spl-rights-preview-") as directory:
        bundle, _ = _certify(Path(directory), workspace, record, payloads)
        outcome = verification.run(bundle, bindings)
    return {"status": "preview" if outcome["status"] == "calculated" else "blocked",
            "review_sha256": digest(record), "sample_outcome": outcome,
            "diagnostics": outcome["diagnostics"], "issuance_status": "unissued"}


def approve(workspace, review_sha256):
    workspace = Path(workspace)
    record, _ = _read_review(workspace)
    if digest(record) != review_sha256:
        fail("RIGHTS_REVIEW_DIGEST_MISMATCH", "Approve the exact review presented to the participant")
    approval = {"profile": PROFILE, "review_sha256": review_sha256}
    _atomic_bytes(workspace / APPROVAL, (canonical(approval) + "\n").encode("utf-8"))
    return {"status": "approved", **approval}


def _approved(workspace):
    try:
        approval = _load(workspace / APPROVAL)
    except FileNotFoundError:
        fail("RIGHTS_APPROVAL_REQUIRED", "Record explicit approval before compiling or running settlement")
    record, payloads = _read_review(workspace)
    if approval != {"profile": PROFILE, "review_sha256": digest(record)}:
        fail("RIGHTS_APPROVAL_MISMATCH", "Approval does not match the current reviewed agreement")
    return record, payloads


def compile_approved(workspace, *, native=False):
    workspace = Path(workspace)
    record, payloads = _approved(workspace)
    destination = workspace / ARTIFACT
    if destination.exists() or destination.is_symlink():
        fail("RIGHTS_ARTIFACT_EXISTS", "This review already has a released artifact")
    with tempfile.TemporaryDirectory(prefix=".spl-rights-", dir=workspace) as directory:
        bundle, receipt = _certify(Path(directory), workspace, record, payloads)
        release = {"profile": PROFILE, "review_sha256": digest(record), "certificate_sha256": digest(receipt),
                   "execution": "pinned-native" if native else "pinned-lean"}
        if native:
            build_record = bundle / "native-build.json"
            release["executable_sha256"] = verification.build_native(
                bundle, expected_certificate=release["certificate_sha256"],
                executable=bundle / "Settlement.exe", build_record=build_record)
            release["native_build_sha256"] = file_digest(build_record)
        write_json(bundle / RELEASE, release)
        if _approved(workspace) != (record, payloads):
            fail("RIGHTS_APPROVAL_MISMATCH", "Approval changed while the release was being prepared")
        os.rename(bundle, destination)
    return {"status": "certified", "artifact": str(destination), **release}


def _released(workspace, record):
    bundle = workspace / ARTIFACT
    try:
        release = _load(bundle / RELEASE)
    except FileNotFoundError:
        fail("RIGHTS_CERTIFIED_ARTIFACT_REQUIRED", "Compile the approved agreement before settlement")
    try:
        receipt = _load(bundle / "certificate.json")
    except FileNotFoundError:
        fail("VERIFICATION_CERTIFICATE_MISSING", "The approved release has no certificate")
    expected = {"consumed.source.spl": record["files"][SOURCE]}
    if LINK in record["files"]:
        expected["consumed.link.json"] = record["files"][LINK]
    if (type(release) is not dict or release.get("profile") != PROFILE or release.get("review_sha256") != digest(record)
            or release.get("execution") not in ("pinned-lean", "pinned-native") or type(receipt) is not dict
            or release.get("certificate_sha256") != digest(receipt) or receipt.get("mode") != record["mode"]
            or type(receipt.get("files")) is not dict
            or {name: pin for name, pin in receipt["files"].items() if name.startswith("consumed.")} != expected):
        fail("RIGHTS_RELEASE_MISMATCH", "The release certificate does not identify the approved agreement and policies")
    if release["execution"] == "pinned-native":
        for name, key in (("Settlement.exe", "executable_sha256"), ("native-build.json", "native_build_sha256")):
            if not (bundle / name).is_file() or file_digest(bundle / name) != release.get(key):
                fail("RIGHTS_NATIVE_RELEASE_MISMATCH", f"The released native file changed or is missing: {name}")
    return bundle, release


def _check_predecessor(predecessor, bindings, bundle, release):
    previous = reload(predecessor)
    if (previous.get("status") != "calculated" or previous.get("review_sha256") != release["review_sha256"]
            or previous.get("verification", {}).get("certificate_sha256") != release["certificate_sha256"]):
        fail("RIGHTS_PREDECESSOR_MISMATCH", "Use a completed result from the same approved release")
    checked = check_source(bundle / "consumed.source.spl",
                           link=bundle / "consumed.link.json" if (bundle / "consumed.link.json").exists() else None)
    supplied = _load(bindings)
    openings = supplied.get("openings") if type(supplied) is dict else None
    closing = previous.get("closing")
    ports = {row["name"] for row in checked.schedule["declarations"] if row["kind"] == "opening"}
    if type(openings) is not dict or type(closing) is not dict or set(openings) != ports or set(closing) != ports:
        fail("RIGHTS_PREDECESSOR_STATE", "Supply the entire typed opening state from the predecessor")
    for name in sorted(ports):
        typ = checked.types[name]
        if (decode_value(openings[name], typ, context=checked.meanings)
                != _decode_output(closing[name], typ, context=checked.meanings)):
            fail("RIGHTS_PREDECESSOR_STATE", f"Opening state differs from completed predecessor: {name}", f"/openings/{name}")


def run(workspace, bindings, output, *, predecessor=None):
    workspace = Path(workspace)
    if predecessor is not None and Path(predecessor).resolve() == Path(output).resolve():
        fail("RIGHTS_OUTPUT_IS_PREDECESSOR", "Use a separate result directory for the successor")
    publication = ArtifactPublication(output)
    try:
        record, _ = _approved(workspace)
        bundle, release = _released(workspace, record)
        with tempfile.TemporaryDirectory(prefix="spl-rights-run-") as directory:
            staged = Path(directory) / "bindings.json"
            staged.write_bytes(verification._read(bindings))
            if predecessor is not None:
                _check_predecessor(predecessor, staged, bundle, release)
            result = verification._execute(bundle, staged, native=release["execution"] == "pinned-native",
                                           evidence_dir=publication.work, expected_certificate=release["certificate_sha256"],
                                           expected_executable=release.get("executable_sha256"))
        result["review_sha256"] = release["review_sha256"]
    except (ValueError, OSError, RecursionError, PublicationError, SPLException) as error:
        result = _blocked(error)
        result.update(emissions={}, periods=[], closing={})
    result.update(profile=RESULT, issuance_status="unissued")
    return publication.finish(result, {"closing-state.json": "closing", "diagnostics.json": "diagnostics"})


def reload(output):
    result = load_completed_result(output)
    if result.get("profile") != RESULT:
        fail("RIGHTS_RESULT_PROFILE", "Expected a completed Rights and Royalties settlement result")
    return result


def _blocked(error):
    diagnostic = (DataError(error.code, error.message, span=error.span).diagnostic()
                  if isinstance(error, SPLException) else verification._diagnostic(error))
    return {"status": "blocked", "diagnostics": [diagnostic]}


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m spl_compiler.rights")
    commands = parser.add_subparsers(dest="command", required=True)
    command = commands.add_parser("review")
    command.add_argument("workspace", type=Path)
    command.add_argument("terms", type=Path)
    command.add_argument("source", type=Path)
    command.add_argument("--link", type=Path)
    command.add_argument("--mode", choices=("single", "series"), default="single")
    command = commands.add_parser("preview")
    command.add_argument("workspace", type=Path)
    command.add_argument("bindings", type=Path)
    command = commands.add_parser("approve")
    command.add_argument("workspace", type=Path)
    command.add_argument("review_sha256")
    command = commands.add_parser("compile")
    command.add_argument("workspace", type=Path)
    command.add_argument("--native", action="store_true")
    command = commands.add_parser("run")
    command.add_argument("workspace", type=Path)
    command.add_argument("bindings", type=Path)
    command.add_argument("output", type=Path)
    command.add_argument("--predecessor", type=Path)
    commands.add_parser("reload").add_argument("output", type=Path)
    arguments = vars(parser.parse_args(argv))
    operation = arguments.pop("command")
    try:
        result = {"review": review, "preview": preview, "approve": approve, "compile": compile_approved,
                  "run": run, "reload": reload}[operation](**arguments)
    except (ValueError, OSError, RecursionError, PublicationError, SPLException) as error:
        result = _blocked(error)
    print(json.dumps(result, indent=2))
    return int(result["status"] == "blocked")


if __name__ == "__main__":
    raise SystemExit(main())
