"""Build or verify a reproducible SPL skill source package."""
from __future__ import annotations

import argparse
from hashlib import sha1, sha256
from io import BytesIO
import json
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess
from zipfile import BadZipFile, ZIP_STORED, ZipFile, ZipInfo


ROOT = Path(__file__).resolve().parent.parent
FORMAT = "spl-royalties-skill-package/1"
MANIFEST = "package-manifest.json"
SKILL = ".agents/skills/royalties-participation/SKILL.md"
REQUIRED = {
    SKILL, "README.md", "lean-toolchain", "lakefile.toml", "lake-manifest.json",
    "SPL/Main.lean", "SPL/Emit.lean", "SPL/Runtime.lean", "SPL/Bindings.lean", "SPL/Series.lean",
    "spl_compiler/royalties.py", "spl_compiler/verification.py",
    "spl_compiler/source_verification.py", "spl_compiler/target_verification.py",
    "cases/certification/aggregate-readable.spl", "cases/certification/row-readable.spl",
    "cases/certification/KernelProof.lean", "cases/numeric-precision/money-rounding.spl",
    "cases/numeric-precision/money-rounding-module.json",
    "cases/verification-combinations/advance-recovery-readable.spl",
    "cases/verification-combinations/advance-recovery-bindings.json",
    "cases/verification-combinations/advance-recovery-module.json",
    "cases/verification-combinations/link_manifest.py", "cases/verification-combinations/reference.json",
    "cases/verification-combinations/policy.md", "cases/verification-combinations/share-bindings.json",
    "cases/validation/sv-receipt-validation.spl", "cases/validation/sv-posting-cost-validation.spl",
    "cases/validation/sv-receipt-validation-module.json", "cases/validation/sv-posting-cost-validation-module.json",
    "docs/spl/readable-language.md", "docs/spl/language-reference.md",
}
WORKFLOW_REQUIRED = {
    "scripts/package_royalties_skill.py", "spl_compiler/rights.py", "docs/spl/skill-distribution.md",
    ".agents/skills/royalties-participation/agents/openai.yaml",
    ".agents/skills/royalties-participation/references/compiler-changes.md",
    ".agents/skills/royalties-participation/references/drafting.md",
    "validation/royalties_skill/prepare.py", "validation/royalties_skill/README.md",
    *(f"validation/royalties_skill/{kind}/{profile}.md" for kind in ("profiles", "rubrics")
      for profile in ("intake", "supplied-agreement", "mixed-currency")),
}
EXTERNAL_ROOTS = {".git", ".lake", "artifacts", "data", "environment", "reference"}
COMMIT = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})\Z")
DEVICE = re.compile(r"(?:AUX|CON|NUL|PRN|COM[1-9]|LPT[1-9])(?:\.|$)", re.IGNORECASE)


def _git(repository, *args):
    process = subprocess.run(["git", *args], cwd=repository, capture_output=True)
    if process.returncode:
        raise ValueError(process.stderr.decode("utf-8", errors="replace").strip())
    return process.stdout


def _files(archive, *, git_archive=False):
    """Read the regular file payload and validate portable extraction names."""
    files, names = {}, set()
    for item in archive.infolist():
        if item.is_dir():
            if git_archive:
                continue
            raise ValueError(f"Unexpected directory entry {item.filename!r}")
        name = item.filename
        path = PurePosixPath(name)
        if (not path.parts or path.is_absolute() or path.as_posix() != name
                or ".." in path.parts or any(char in name for char in '\\:<>?*"|\x00')
                or any(part.endswith((" ", ".")) or DEVICE.match(part) for part in path.parts)
                or path.parts[0].casefold() in EXTERNAL_ROOTS
                or "__pycache__" in path.parts):
            raise ValueError(f"Invalid package path {name!r}")
        folded = name.casefold()
        if folded in names:
            raise ValueError(f"Duplicate package path {name!r}")
        if stat.S_IFMT(item.external_attr >> 16) not in {0, stat.S_IFREG}:
            raise ValueError(f"Expected a regular package file at {name!r}")
        names.add(folded)
        files[name] = archive.read(item)
    return files


def _inventory(files):
    return {name: sha256(data).hexdigest() for name, data in sorted(files.items())}


def _check_tree(repository, commit, files):
    records = _git(repository, "ls-tree", "-rz", commit).decode("utf-8").split("\x00")
    tracked = {}
    for record in records[:-1]:
        meta, path = record.split("\t", 1)
        mode, kind, identity = meta.split(" ")
        if kind != "blob" or mode not in {"100644", "100755"}:
            raise ValueError(f"Tracked package member is not a regular file: {path}")
        tracked[path] = (int(mode, 8), identity)
    if tracked.keys() != files.keys():
        raise ValueError("Git archive does not contain the complete tracked file inventory")
    object_hash = sha1 if len(commit) == 40 else sha256
    for name, data in files.items():
        blob = object_hash(f"blob {len(data)}\x00".encode("ascii") + data)
        if blob.hexdigest() != tracked[name][1]:
            raise ValueError(f"Archive bytes differ from the Git object for {name}")
    return {name: mode for name, (mode, _) in tracked.items()}


def _toolchain(files):
    # Historical pilot commits can reproduce their original checkout. A revision
    # with the packaged workflow ships its full documentation and trial inputs.
    required = REQUIRED | WORKFLOW_REQUIRED if files.keys() & WORKFLOW_REQUIRED else REQUIRED
    absent = sorted(required - files.keys())
    if absent:
        raise ValueError("Missing required package files: " + ", ".join(absent))
    pin = files["lean-toolchain"].decode("utf-8").strip()
    if re.fullmatch(r"leanprover/lean4:v\d+\.\d+\.\d+", pin) is None:
        raise ValueError("Expected an exact Lean toolchain version")
    return pin


def _verify_bytes(payload, expected_sha256=None):
    archive_hash = sha256(payload).hexdigest()
    if expected_sha256 is not None and expected_sha256 != archive_hash:
        raise ValueError("Archive SHA-256 differs from the expected digest")
    with ZipFile(BytesIO(payload)) as archive:
        files = _files(archive)
    if MANIFEST not in files:
        raise ValueError("Missing package manifest")
    manifest = json.loads(files.pop(MANIFEST))
    if (type(manifest) is not dict or manifest.keys() != {"format", "source_commit", "toolchain", "skill", "files"}
            or manifest["format"] != FORMAT or manifest["skill"] != SKILL
            or type(manifest["source_commit"]) is not str or not COMMIT.fullmatch(manifest["source_commit"])):
        raise ValueError("Invalid package manifest")
    if manifest["toolchain"] != _toolchain(files) or manifest["files"] != _inventory(files):
        raise ValueError("Package payload differs from its manifest")
    return {"source_commit": manifest["source_commit"], "toolchain": manifest["toolchain"],
            "files": len(files), "sha256": archive_hash}


def build(output, *, revision="HEAD", repository=ROOT):
    """Package the exact source files at a Git commit."""
    commit = _git(repository, "rev-parse", "--verify", "--end-of-options", revision + "^{commit}").decode().strip()
    archive_bytes = _git(repository, "archive", "--format=zip", commit)
    with ZipFile(BytesIO(archive_bytes)) as source:
        files = _files(source, git_archive=True)
    modes = _check_tree(repository, commit, files)
    if any(name.casefold() == MANIFEST.casefold() for name in files):
        raise ValueError("The source tree contains the reserved package manifest path")
    manifest = {"format": FORMAT, "source_commit": commit, "toolchain": _toolchain(files),
                "skill": SKILL, "files": _inventory(files)}
    files[MANIFEST] = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode("utf-8")
    payload = BytesIO()
    with ZipFile(payload, "w", compression=ZIP_STORED) as archive:
        for name, data in sorted(files.items()):
            info = ZipInfo(name)
            info.create_system = 3
            info.external_attr = modes.get(name, stat.S_IFREG | 0o644) << 16
            archive.writestr(info, data)
    contents = payload.getvalue()
    checked = _verify_bytes(contents)
    destination = Path(output)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("xb") as stream:
        stream.write(contents)
    return checked


def verify(archive, *, expected_sha256=None):
    return _verify_bytes(Path(archive).read_bytes(), expected_sha256)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    build_command = commands.add_parser("build")
    build_command.add_argument("output", type=Path)
    build_command.add_argument("--revision", default="HEAD")
    verify_command = commands.add_parser("verify")
    verify_command.add_argument("archive", type=Path)
    verify_command.add_argument("--sha256", dest="expected_sha256")
    options = vars(parser.parse_args(argv))
    command = options.pop("command")
    try:
        result = (build if command == "build" else verify)(**options)
    except (BadZipFile, OSError, RuntimeError, ValueError) as error:
        parser.exit(1, f"Package failed: {error}\n")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
