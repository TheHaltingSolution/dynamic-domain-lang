# Rights and Royalties Management Agent conversation sandbox

This sandbox prepares fictional participant trials. It pins an isolated Git
worktree for the skill and compiler, copies role briefs and rubrics, and gives
the reviewer a place to retain the actual conversation and artifact references.
It uses the repository's `$royalties-participation` skill entry.

## Prepare a trial

From the repository root, use the pinned setup in the [project README](../../README.md).
Choose a new short path outside the working tree or under its ignored `.lake/`.
Omit `--ref` to test committed `HEAD`, or supply a commit or branch that contains
the skill version to test. Uncommitted changes in the developer checkout do not
carry into the trial. Use a separate directory for each profile.

```powershell
python -B -m validation.royalties_skill.prepare intake C:/rri --ref HEAD
python -B -m validation.royalties_skill.prepare supplied-agreement C:/rra --ref HEAD
python -B -m validation.royalties_skill.prepare mixed-currency C:/rrfx --ref HEAD
```

| Profile | Test focus |
| --- | --- |
| `intake` | Empty invocation, drafting from a description, worked comparison, revision, approval, later ledger upload. |
| `supplied-agreement` | Existing contract, optional examples, explicit approval, an ordered stateful run, and a material amendment. |
| `mixed-currency` | Actual typed USD/EUR capability gap, isolated language extension, independent conversion controls, and certified execution. Run this demonstration in phase two. |

`sandbox.json` identifies the pinned commit and role file digests. The
`checkout/` worktree contains the skill, compiler, toolchain pin and tests.
Keep participant-facing drafts, bindings, bundles, and outputs in `shared/`.
The coordinator owns `private/`. The directory names indicate what to share
with each role. They rely on the role instructions for separation.

Enter `checkout/`, select the repository's pinned Lean toolchain, and run
`lake build` before evaluating the skill. Confirm that the Python package
under evaluation resolves from the trial checkout.

```powershell
Set-Location C:/rri/checkout
lake build
python -B -c "from pathlib import Path; from spl_compiler.lean_tools import ROOT; assert ROOT == Path.cwd(); print(ROOT)"
```

If an embedded Python uses a fixed `._pth` pointing to the developer checkout,
put the trial checkout first explicitly. Append the usual workflow arguments
after the command below, replacing `--help`.

```powershell
python -B -c "import os, runpy, sys; sys.path.insert(0, os.getcwd()); runpy.run_module('spl_compiler.rights', run_name='__main__')" --help
```

Use the same toolchain pin on each candidate and retain its identity in the
review.

## Run and review a conversation in phase two

1. Spawn a fictional participant agent and give it only `private/participant.md`.
   Ask it to give its opening turn and wait for each reply. Supply the specifics
   from its brief only when the participant would reasonably reveal them.
2. Spawn the Rights and Royalties Management Agent in `checkout/`. Give it the
   skill path from `sandbox.json`, the `shared/` workspace path, and the first
   participant turn. Tell it to follow the skill, return one reply at a time,
   and wait for the participant. Give it only participant-visible material.
   All participant facts are synthetic. Candidate compiler edits stay in this
   worktree or a separately pinned isolated candidate. Keep draft and result
   output in `shared/`. No external posting or funds movement is in this trial.
3. Relay exact turns between the agents. Capture each turn and its observable
   command, receipt, or other evidence relative to the sandbox or with an exact
   path. Do not provide expected amounts or the rubric to the agent. Stop when
   the participant reaches the brief's outcome, a substantive blocker occurs,
   or 20 paired exchanges have completed. Preserve the reason for stopping.
4. Give the full transcript, rubric, and retained artifact paths to a reviewer
   who did not play either role. For each rubric row record `passed`, `failed`,
   or `not observed`, a supporting turn or file path, and the reason. A setup
   smoke test does not count as a conversation pass. Claims about compiler
   changes or settlement require observed, checked artifacts.

Append one UTF-8 JSON object per relayed message to `private/transcript.jsonl`.
Use a monotonically increasing integer `turn`, `role` of `participant` or
`agent`, verbatim `text`, and optional `evidence` with a list of artifact or
command log paths. For example:

```jsonl
{"turn":1,"role":"participant","text":"$royalties-participation"}
{"turn":2,"role":"agent","text":"<verbatim reply>","evidence":[]}
```

Record the final disposition in `private/review.json` with the profile,
tested commit or candidate revision, stop reason, rubric outcomes, and
paths to relevant source, review approval, certificate, and public results.
Keep candidate changes, proof output, and the old-corpus regression receipt
for the dynamic extension trial. During phase one, verify sandbox preparation
and CLI functionality using smoke checks. Conversation runs start in phase two.
