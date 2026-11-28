"""Prepare a reproducible, isolated conversation evaluation for the royalties skill."""

from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SKILL = Path(".agents/skills/royalties-participation/SKILL.md")
PROFILES = ("intake", "supplied-agreement", "mixed-currency")


def _git(repository: Path, *args: str) -> str:
    return subprocess.check_output(
        ["git", "-C", str(repository), *args], text=True, encoding="utf-8"
    ).strip()


def prepare(profile: str, output: Path, *, repository: Path = ROOT, ref: str = "HEAD") -> dict:
    if profile not in PROFILES:
        raise ValueError(f"Unknown profile {profile!r}")
    repository = repository.resolve()
    output = output.resolve()
    if output == repository / ".lake" or (
        output.is_relative_to(repository) and not output.is_relative_to(repository / ".lake")
    ):
        raise ValueError("Choose a new directory outside the checkout or under its .lake directory")
    source = _git(repository, "rev-parse", "--verify", "--end-of-options", f"{ref}^{{commit}}")
    _git(repository, "cat-file", "-e", f"{source}:{SKILL.as_posix()}")
    profile_source = HERE / "profiles" / f"{profile}.md"
    rubric_source = HERE / "rubrics" / f"{profile}.md"
    brief, rubric = profile_source.read_bytes(), rubric_source.read_bytes()

    output.mkdir(parents=True)
    checkout = output / "checkout"
    _git(repository, "worktree", "add", "--quiet", "--detach", "--", str(checkout), source)
    shared = output / "shared"
    private = output / "private"
    shared.mkdir()
    private.mkdir()
    (private / "participant.md").write_bytes(brief)
    (private / "rubric.md").write_bytes(rubric)
    (private / "transcript.jsonl").touch()

    record = {
        "format": "spl-royalties-conversation-sandbox/1",
        "profile": profile,
        "source_commit": source,
        "checkout": "checkout",
        "skill": (Path("checkout") / SKILL).as_posix(),
        "shared": "shared",
        "participant_prompt": "private/participant.md",
        "review_rubric": "private/rubric.md",
        "transcript": "private/transcript.jsonl",
        "participant_prompt_sha256": sha256(brief).hexdigest(),
        "review_rubric_sha256": sha256(rubric).hexdigest(),
    }
    (output / "sandbox.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8", newline="\n")
    return record


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", choices=PROFILES)
    parser.add_argument("output", type=Path, help="New short-path directory for this trial")
    parser.add_argument("--ref", default="HEAD", help="Git revision to evaluate")
    options = parser.parse_args(argv)
    try:
        manifest = prepare(options.profile, options.output, ref=options.ref)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(f"Could not prepare sandbox: {error}", file=sys.stderr)
        return 1
    print(json.dumps(manifest, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
