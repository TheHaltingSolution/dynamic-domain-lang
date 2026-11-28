# Distribute the Rights and Royalties Management Agent

The source package keeps the repository-local skill, compiler, verifier,
runtime, example inputs, policies, and tests together. It carries the exact
Lean toolchain pin. Install Lean through Elan and use Python 3.12 for the
Python commands below. The archive leaves machine-specific build products and
toolchain installations outside the package.

## Build and check a release ZIP

From the source checkout, give the package builder a committed revision and a
fresh output path outside the source tree.

```powershell
python -m scripts.package_royalties_skill build C:/spl-distribution/royalties-skill.zip --revision HEAD
python -m scripts.package_royalties_skill verify C:/spl-distribution/royalties-skill.zip
```

`build` reads exact Git archive bytes from the resolved commit. A fixed ZIP
entry order, timestamp, and storage method give that commit a reproducible
archive. The embedded `package-manifest.json` binds the commit ID, toolchain
pin, skill entry point, and SHA-256 of each member. `verify` checks the archive
inventory, required source and fixture files, toolchain pin, and every member
digest. A distributor can pass the printed archive digest through a trusted
channel. Use `verify ARCHIVE.zip --sha256 DIGEST` to check the downloaded file
against that digest before extracting it. With only the ZIP on Windows, use
`Get-FileHash -Algorithm SHA256 ARCHIVE.zip` and compare its output with the
trusted digest.

## Open the package as an agent project

1. Extract the verified archive into its own workspace. Keep the directory
   layout, including `.agents/skills/royalties-participation` and the `cases/`
   tree. The sample contracts use relative registry locators and exact policy
   pins. For the Windows ahead-of-time build, use a short path without spaces
   such as `C:/spl-rights`.
2. In the extracted workspace, run `lake build` and `lake exe smoke` with
   the package's `lean-toolchain`. Use the setup in the [repository README](../../README.md)
   for this project's existing external toolchain location. Run
   `python -m spl_compiler.rights --help` to check that the packaged workflow
   is available from the extracted root.
3. Open a chat in that workspace and select the `royalties-participation`
   skill. Give it existing contract terms or describe the agreement you want
   to draft. The [skill instructions](../../.agents/skills/royalties-participation/SKILL.md)
   route drafting, review, explicit approval, certification, and later input
   uploads.

The [workflow commands](../../.agents/skills/royalties-participation/references/commands.md)
cover preparing an exact review, compiling a sample preview, approving and
compiling a release, and executing and reloading a completed settlement. Try
the two-receipt
[rounding example](../../.agents/skills/royalties-participation/references/rounding-review.md)
or the [advance-recovery series](../../cases/verification-combinations/README.md)
with its linked policy and validator closure. A generated settlement still
requires its own certificate. The archive manifest describes the shipped
source files.

## Compiler repair workspace

Use a Git checkout containing the manifest's exact source commit to prepare
an isolated repair candidate. The distribution ZIP supplies the ordinary
draft and settlement workflow. Git history and worktree metadata belong to
the separate repair checkout. Keep the candidate, proof and regression
evidence there, and preserve the original approved schedule and release
artifact. [Packaging plan](skill-packaging-plan.md)
