# SPL research and implementation handoff

29 November 2026. The project has a bounded film and television royalty DSL,
a comparative certificate gate, a packaged Rights and Royalties Management
Agent, and two recorded sets of conversation trials. The latest code makes the
financial part of Readable SPL easier to review. The owner said the three new
review drafts look good and requested this handoff. The next conversation trial
should test the revised language and skill, particularly fidelity to the
English agreement and proactive explanation of compiler changes.

## Current repository state

- The checkout is `C:/TheHaltingSolution/dynamic-domain-lang`. The last code
  commit is `39b7609f938866dee0e2b49a193518852e993e7a` on
  `feature/spl-skill-packaging`. That branch has no remote branch as of this
  handoff. `origin/main` is `3113c45`, the merge of PR #3. The earlier
  `feature/spl-certification-testing` branch is at `5594d8b`.
- The two USD/EUR candidates remain isolated. `c99f033` is the original trial
  candidate in `C:/rrd-f/checkout`. `0e00e079` is the fresh rerun candidate in
  `C:/rr2f/candidate`. Both are detached commits with durable source archives
  and diffs. `C:/rr2f/checkout` is the rerun's untouched baseline `715c63e`.
- `C:/spl-readable-fx-review` is a separate `0e00e079` worktree with working
  edits to `SPL/Readable.lean` and `spl_compiler/readable.py`. This overlay
  produced the latest North Harbor review result. Treat it as an experimental
  composition and keep its evidence separate from either committed FX trial.
- The owner's approval of how the new example contracts read was presentation
  feedback. Any settlement release from a rewritten schedule still needs its
  own exact participant approval and certificate. Preserve all older approved
  schedules, their result files, and the old experiment archives.
- No project build, test, or experiment process was found running at this
  checkpoint. The isolated worktrees and retained files are still present.

Start with [AGENTS.md](../../AGENTS.md), the [repository setup](../../README.md),
and the [Lean resource index](../lean-resources.md). Use the pinned
`leanprover/lean4:v4.35.0` in [lean-toolchain](../../lean-toolchain).

## Mission and scope

**Research goal.** Produce a paper grounded in reproducible evidence about what
a dynamic domain-specific language and its agent can do. The application is
film and television rights, royalties, and participation. The compelling
experiment follows a request from agreement review through exact settlement
and, when necessary, an isolated compiler extension. Preserve the failures and
the evidence that limits each claim. The owner wants a bounded research
implementation and a measured capacity envelope. A large production platform
is outside the current goal. [Bounded research checkpoint](release-checkpoint-2026-11-25.md)

**Product goal.** A participant can invoke `$royalties-participation`, supply
agreement terms or describe a deal, review an English draft and a readable SPL
schedule, see optional worked examples, and approve a specific source and link
identity. A checked settlement takes typed input and opening state and returns
exact amounts, useful diagnostics, and closing state. Ordered periods run in
the artifact itself. A successful public publication supports reload and exact
predecessor checks. The agent reports calculated, unissued amounts. Financial
choices, eligibility, source fact authority, and actual payment authorization
come from the participants and their evidence. [Packaging plan](skill-packaging-plan.md)

**Verification goal.** Every delivered runnable artifact needs a checked
certificate. The comparative path independently checks authored SPL against the
native typed IR, then Lean checks equality of the emitted calculation and entry
point against a separately generated reference. The claim ranges over decoded
inputs and opening state for that artifact. The independent Python reference
and shared primitives remain assumptions of that claim. The pinned
Lean-to-native pipeline is a trusted dependency with build and executable
identity checks. Broad certificate availability is a coverage goal. If a
well-formed contract exposes a gap, report where it stopped and allow an
authorized isolated repair or versioned extension. The owner accepted this
per-artifact release requirement in place of requiring a theorem that every
possible well-formed contract obtains a certificate. [Testing strategy](testing-strategy.md) ·
[General verification design](general-verification-design.md)

**Authoring goal.** Make the financial section read like the agreement. Show
the recipient, period, arithmetic, rounding point, and reported results using
defined Readable SPL phrases. Put supporting record construction, identifiers,
guards, and incorporated policies in the technical appendix. A named `Check`
keeps the guard at the relevant point in the calculation. The appendix and
linked policies still govern executable behavior and need participant review.
Use exact, named phrases for operations that need technical bindings.
[Readable SPL grammar](readable-language.md#closed-grammar)

## History and earlier handoffs

| Checkpoint | Work and evidence |
| --- | --- |
| Initial research and compiler work | The toy Lean lowering established proof infrastructure. The project then built the native SPL parser, checker, interpreter, and emitter, an independent Python implementation, exact financial operators, linked modules, and synthetic contract fixtures. The first authored examples include Skouras, Lionsgate, and RQ-07. The Quest and conformance sessions developed original-fact controls, typed and dimensional cases, and validation campaigns. [Compiler handoff](compiler-handoff.md) · [23 November session handoff](session-handoff.md) · [Conformance ledger](conformance-ledger.md) |
| 25 November bounded integration | Tagged source `87d140d` passed 1,558 methods across 12 frozen Windows worktrees. Qualified work includes reserve stages, cross-contract burden, ordered gates, corrections, typed reporting, physical relationships, compact audit output, and genuine saved-state carry. RR03 measured the representative medium workload. PR #2 later merged at `74bc8c8`. [25 November handoff](session-handoff-2026-11-25.md) · [Release evidence](release-evidence-2026-11-25.json) · [Capacity envelope](capacity-envelope.md) |
| 26 November verification direction | The owner selected authored Readable SPL as the meaning boundary and separated proof, input admission, participant review, and deployed checks. `8f47311` implemented the two-receipt rounding pilot and a scoped receipt identity proof. `71c4371` generalized comparative certificates, proved artifact-owned series sequencing and atomic failure, and added linkable receipt and posted-cost validators. Its frozen run passed 1,591 methods. [26 November handoff](session-handoff-2026-11-26.md) · [Pilot](certification-pilot.md) · [Series proof](../../SPL/Series.lean) · [Validation examples and proof scope](../../cases/validation/README.md) |
| 27 November release gate | `8726953` recorded the owner’s per-artifact gate and packaging plan. `31ff29c` added staged diagnostics, three new contract combinations, and atomic publication of certified bundles. The initial run exposed a legacy interpreter/trace diagnostic mismatch. `5594d8b` restored the wire format and passed 1,610 methods on a new frozen run. All 79 tracked selectors certified in single and series modes. The original 76 retained identical bundle file pins. PR #3 merged at `3113c45`. [Release gate design](general-verification-design.md#diagnostics-and-the-artifact-release-gate) |
| 28 November phase-one skill | `a5ff658` added the general approval and settlement CLI, distribution ZIP builder, and sandbox with three fictional participants. All 36 focused tests passed. A clean extraction built with the pin and executed the complete review, preview, approval, native compile, series run, and reload workflow. [Distribution guide](skill-distribution.md) · [Sandbox](../../validation/royalties_skill/README.md) |
| Conversation trials and revision | The original trio ran from `a5ff658` and passed 13 of 14 rubric items. `715c63e` improved the skill’s guidance on explaining compiler changes and keeping the main schedule readable. Fresh skill agents reran the three profiles from that commit using controlled participant replay. The second set passed the original 14 rubric items with separate timing and agreement-fidelity findings described below. |
| Latest Readable SPL | `39b7609` added named reports, explicit rounding, totals and counts, comparisons, a technical appendix, named validation groups, and an executable calendar-month guard. It also added the month-boundary control to the intake profile, rubric, and drafting guidance. Both frontends were updated. The latest review drafts and their synthetic inputs are tracked. [Review examples](examples/readable-review/README.md) |

The [implementation report](implementation.md), [finite completion inventory](completion-backlog.json),
[atomic case coverage](c1-coverage.md), and [historical active-work log](active-work.md)
are useful for particular cases. The dated handoffs and release receipts give
their scope. Treat earlier proposed workloads and open-item lists as planning
history when later owner decisions narrowed them. [RR04 and LD03 integration](rr04-ld03-integration.md)

## Conversation findings and their interpretation

| Case | What the trials established | What to carry forward |
| --- | --- | --- |
| First Light | The positive March run calculates USD 0.11 for Avery and has empty carry. Two one-cent receipts at 50% distinguish USD 0.00 row rounding from USD 0.01 aggregate rounding. The original agent blocked the month-only ledger and asked for actual settlement dates. The rerun first used a disclosed March 1 date witness, then ran again using the supplied March 5 and 24 dates. | Preserve that date provenance difference. Ask for exact dates when the interface declares them as facts. The fresh draft accepted a two-month batch and paid USD 0.16 in a separate probe. The English agreement required a calendar month, while its SPL checked membership in an arbitrary supplied `Period`. A sound translation certificate can still hold for that incorrect formalization. |
| Quiet Bay | The agent offered examples, respected the participant's skip choice, and waited for explicit approval. January earned and recovered USD 20.00, carrying USD 10.00. February earned USD 15.00, recovered USD 10.00, and paid USD 5.00. The proposed 20% amendment remained in review. | Preserve the original approved result and amendment identity. The rerun first blocked on bare JSON numbers for exact integer fields, then succeeded with exact strings and unchanged facts. The reviewer also recorded a broken participant-facing release link in one turn. |
| North Harbor | Both fresh-context agent trials reproduced baseline native `Money<EUR>` rejection and showed a record-backed encoding could already do the arithmetic. The genuine integration requirement was checked native types and explicit directed conversion. Both agents built distinct isolated candidates. The native complete batch produced USD 150.00 gross and USD 15.00 for Imani, with zero closing state. EUR-only produces USD 11.00. Wrong, missing, ambiguous, or reversed quote evidence blocks the covered cases. | Keep the two implementations distinct. The first trial failed the transcript's explanation criterion despite technical evidence. The revised skill produced the full explanation in the rerun after a participant follow-up, before actual approval. The earlier incomplete explanation and approval solicitation remain a separate timing finding. A coordinator Lean proof covers each candidate's conversion primitive under explicit typed-value premises. It is separate from the agent's comparative certificate. |

The original North Harbor candidate is `c99f0332ee7b56437f77a2d385cbd807dc973fc5`
with feature `spl.fx-usd-eur/1`. Its frozen regression passed 1,623 methods.
The fresh candidate is `0e00e0791147990a10a487edf45743b5ab07a665` with
`spl.fx.eur-usd/1`. Its frozen regression passed 1,622 methods. The fresh
candidate `450f672` was superseded after a focused test expected the wrong
exception type. Keep that stopped replay separate from the final receipt.
Each completed candidate preserved the earlier 79 selectors and their bundle
file digests. The fresh candidate also certified its added FX selector.

These are synthetic observations with one conversation per profile per round.
The fresh rerun replayed participant inputs in new agent contexts. Approval
identities were substituted, and a new FX follow-up was recorded. Role
separation is by orchestration and instructions on a shared host. The study
retains actual actor outputs and independent reviews, including supplemental
tests that were run outside the conversations. The evidence can support
specific case claims with assumptions stated. It provides no success rate for
unseen contracts, models, or workflows.

## Verification at the latest code checkpoint

- `39b7609` passed the pinned Lake build, both smoke executables, the Lean
  Readable check, and 42 focused Python tests. All 79 existing selectors
  certified in single-period and series modes with unchanged source, link,
  typed IR, and emitted Lean file digests against the prior census.
- [First Light review draft](examples/readable-review/first-light.spl) returns
  USD 0.11 on March and blocks the combined March–April and midmonth-to-midmonth
  controls. `Account for each calendar month.` now enforces a first-day start
  and exclusive first-day-of-next-month end.
- [Quiet Bay review draft](examples/readable-review/quiet-bay.spl) retains
  the USD 10.00 advance carry and USD 5.00 February payable. Its named appendix
  checks run at their designated positions, including the nonnegative-net
  check after net is defined.
- [North Harbor review draft](examples/readable-review/north-harbor-fx.spl)
  matched the approved rerun's full native emissions, closing, and diagnostics
  in the separate `0e00e079` frontend overlay. Typed FX is isolated from the
  packaging branch. See the [review reproduction notes](examples/readable-review/README.md).
- The 1,610-method shared release receipt is for `5594d8b`. The 1,623- and
  1,622-method receipts belong to their two specific FX candidates. The latest
  Readable review has focused and census evidence. The next conversation trial
  using these authoring changes is still pending.

## Where to find the implementation and retained evidence

| Need | Location |
| --- | --- |
| Language and supported features | [Readable language](readable-language.md), [language reference](language-reference.md), [feature inventory](release-feature-inventory.md), [typed core](core-and-compilation.md). |
| Generate and inspect lowering | [Native Readable frontend](../../SPL/Readable.lean), [Python Readable frontend](../../spl_compiler/readable.py), [compiler CLI](../../SPL/Main.lean), [Lean emitter](../../SPL/Emit.lean). Use `spl check` for preflight and `spl expand` for expansion plus authored span mapping. |
| Certificates and proof boundary | [Release gate](../../spl_compiler/verification.py), [source correspondence](../../spl_compiler/source_verification.py), [target comparison](../../spl_compiler/target_verification.py), [proof lemmas](../../SPL/Proofs.lean), [context proofs](../../SPL/ContextProofs.lean), [validation proof](../../SPL/ValidationProofs.lean). |
| Input and publication | [Bindings](../../SPL/Bindings.lean), [data and run contract](data-and-run-contract.md), [publication design](artifact-publication-design.md), [compact-v2](compact-publication.md), [public result reader](../../spl_compiler/artifacts.py), [v1 carry evidence](v1-carry-receipt.md). |
| Participant workflow | [Skill entry](../../.agents/skills/royalties-participation/SKILL.md), [drafting and examples](../../.agents/skills/royalties-participation/references/drafting.md), [commands](../../.agents/skills/royalties-participation/references/commands.md), [compiler changes guide](../../.agents/skills/royalties-participation/references/compiler-changes.md), [rights CLI](../../spl_compiler/rights.py). |
| Trials and rubrics | [Sandbox procedure](../../validation/royalties_skill/README.md), [fictional profiles](../../validation/royalties_skill/profiles), [rubrics](../../validation/royalties_skill/rubrics), [owner FX decision](ld03-owner-decision.md), [extension plan](self-modifying-compiler-demo-plan.md). |
| Reproduction and regression | [Release runner instructions](release-reproduction.md), [frozen runner](../../scripts/spl_release_verification.py), [certificate census](../../scripts/spl_verification_census.py), [CI matrix](../../.github/workflows/lean.yml), [latest focused tests](../../Tests/test_readable_review.py). |

The external project root is `C:/Projects/Film_TV_participation_dynamic_DSL`.
Its `reference/lean4/` holds the pinned Lean manuals. `environment/elan/` and
`environment/python/` hold the local tools. `ResearchAgent/documents/` holds
research and financial-policy inputs. The [RR04 and LD03 integration index](rr04-ld03-integration.md)
links the external research inputs to the repository decisions. Large receipts,
datasets, packages, and native artifacts live under `artifacts/spl/`.

| Evidence | Location under `artifacts/spl/` |
| --- | --- |
| Bounded release and its later verified phases | `release-regression-87d140d-20261125-a/combined/verification.json`, `general-verification-regression-71c4371-a/combined/verification.json`, and `certification-release-gate-regression-5594d8b-a/combined/verification.json`. |
| Packaged skill at `a5ff658` | `rights-skill-package-a5ff658-a/royalties-skill-a5ff658.zip`, `package.json`, and `workflow.json` in the same folder. ZIP SHA-256 `7630c102bb707810c120ecdb9c2412cdb96b389bf71c63f5cf79aa23d7918752`. |
| Original conversation study | [Evidence index](/C:/Projects/Film_TV_participation_dynamic_DSL/artifacts/spl/royalties-conversation-trials-20261128-a/evidence-index.json). Same folder includes protocol, transcripts, reviews, three case ZIPs, `candidate-c99f033.zip`, `candidate.patch`, independent Lean supplement, and `regression-c99f033-a/combined/verification.json`. Live outputs remain under `C:/rrd-i/shared`, `C:/rrd-s/shared`, and `C:/rrd-f/shared`. |
| Controlled rerun | [Evidence index](/C:/Projects/Film_TV_participation_dynamic_DSL/artifacts/spl/royalties-conversation-fresh-rerun-715c63e-a/evidence-index.json). Same folder includes exact original and rerun `.spl` copies, separate two-month probe inputs and results, `candidate-0e00e079.zip`, its patch, independent Lean supplement, and `fx-regression-final/combined/verification.json`. Live outputs remain under `C:/rr2i/shared`, `C:/rr2s/shared`, and `C:/rr2f/shared`. Substitutions and the elicited FX explanation are in the transcript. |
| Latest Readable review | `readable-surface-review-20261128-a/compatibility-comparison.json`, `census-single.json`, `census-series.json`, and `north-harbor/comparison.json` with its bundle and publication. The tracked review copies and inputs are in `docs/spl/examples/readable-review/`. |

For direct inspection, the controlled rerun archive folder has exact
`first-light.original.spl`, `quiet-bay.original.spl`, and
`north-harbor.original.spl` copies alongside their `.rerun.spl` counterparts.
The copies were checked against the consumed-source certificate pins. The
fresh approved source paths are:

- [First Light](/C:/rr2i/shared/review-aggregate-v3/artifact/consumed.source.spl)
- [Quiet Bay](/C:/rr2s/shared/review03/artifact/consumed.source.spl)
- [North Harbor](/C:/rr2f/shared/typed-review/artifact/consumed.source.spl)

## Practical lessons and reproduction safeguards

1. **Test the English-to-SPL step directly.** Trace every material agreement
   restriction to a rule or an explicit input assumption. Show a valid input
   and a discriminating invalid one. March-only success could not expose the
   omitted monthly guard. The two-month probe did. Resolve a discrepancy and
   rerun both controls before asking for approval when examples are in scope.
2. **Separate conversational performance and technical success.** Ask for
   explicit approval of the exact review and links. “Looks good” and a request
   to try another batch are review. Skipping examples is allowed and still
   leaves approval pending. Before soliciting approval of a compiler change,
   state the new rule and the actual compiler, runtime, verifier, and test
   changes in the conversation. A diff is supporting evidence. Record when a
   reviewer or participant had to elicit the explanation.
3. **Keep facts and transport faithful.** Preserve original IDs, decimal
   strings, currency and unit tags, dates, source references, and typed opening
   state. Bare JSON numbers blocked one trial. The approved fact set should
   distinguish exact dates from a month-only membership witness. Reload a
   completed predecessor and compare its typed closing values to the supplied
   openings. The authored schedule supplies economic continuity and scope.
4. **Freeze the actual experiment.** Pin the code, toolchain, approvals, link
   manifests, synthetic facts, expected outputs, and rubric before running.
   Use new roles with `fork_turns="none"`, separate trial worktrees, and a
   reviewer who played neither role. Preserve verbatim messages with hashes,
   tool outputs, blocked runs, source and proof bytes, and the later runner
   receipts. Log substitutions, coordinator interventions, and supplements
   separately. Keep the original result if a correction makes a later attempt
   succeed.
5. **Build coherently and verify import origin.** The external embedded
   Python's `._pth` can import the developer checkout even with another CWD.
   Prepend the trial checkout to `sys.path` and assert `lean_tools.ROOT` before
   running. Use Lake to build imported Lean modules and native objects. Direct
   `lean -o` into Lake build directories previously mixed native symbol
   identities. A fresh disposable build in the intended worktree restored
   coherence. A rebuild during certification can change the runtime hash and
   correctly block a check. Keep census and certificate runs on stable builds.
6. **Watch Windows paths and process state.** Use short, space-free trial and
   output paths for audited native builds. A live Windows read of `progress.json`
   can contend with replacing it and stop a shard. Read test logs and terminal
   `verification.json` receipts, and use process IDs for liveness. Terminal
   receipts take precedence since PIDs can be reused. Retain failed or superseded
   receipts and rerun in fresh worktrees. The 12 shards share setup and run
   disjoint method subsets. The combined runner receipt verifies the exact union.
7. **Protect compatibility and proof scope.** Keep the interpreter's legacy
   error wire format in parity with trace streaming when changing compiler
   diagnostics. Prove or test the actual new runtime rule independently when
   two generated translations share a primitive. Preserve saved-state replay,
   numeric dimensions, and prior result and executable identities. Keep
   archived state relationships and audit claims within the tested profile.
8. **Preserve facts and audit semantics at the correct boundary.** Prior
   custody failures came from reconstructing original facts or state with a
   harness that lost identities. Use the actual completed public result for
   successor state and keep original fact IDs through projection and sorting.
   A record with `numerator` and `denominator` fields must stay a record unless
   its type identifies it as a rational. Record whether rejection occurred
   before source execution or within SPL and assert the deciding diagnostic.
   Scoped joins, recipient checks, and allocation conservation protect different
   claims and each needs evidence when used.
9. **Measure the supported workload before optimizing.** An older 1,000-record
   array-v1 audit reconstruction hit the 64 MiB guard. Compact-v2 qualified
   its measured cohort with separate public reload and actual carry. Report
   absolute time and memory with workload, profile, and commit. The owner
   considered about 41 seconds acceptable for the earlier workload. A large
   audit share alone is insufficient reason to open a performance rewrite.

Older pitfalls around hygienic settlement roles, report record keys that
resemble rationals, resource guards for large audit outputs, original-fact
custody, and source-versus-admission negatives remain relevant. [25 November practical lessons](session-handoff-2026-11-25.md#9-practical-lessons-and-pitfalls) ·
[26 November failure history](session-handoff-2026-11-26.md#failure-history-and-lessons)

For a fresh checkout on this workstation:

```powershell
$project = 'C:/Projects/Film_TV_participation_dynamic_DSL'
$env:ELAN_HOME = "$project/environment/elan"
$env:PATH = "$env:ELAN_HOME/bin;$env:PATH"
$python = "$project/environment/python/python.exe"
lean --version
lake build
lake exe smoke
lake exe spl_smoke
& $python -B -c "import os,sys; from pathlib import Path; sys.path.insert(0,os.getcwd()); from spl_compiler.lean_tools import ROOT; assert ROOT == Path.cwd()"
```

Read [the sandbox commands](../../validation/royalties_skill/README.md) for
invoking modules in an isolated checkout with embedded Python. Use
`python -m spl_compiler.rights review|preview|approve|compile|run|reload` for
new participant work. The package builder is
`python -m scripts.package_royalties_skill build OUTPUT.zip --revision COMMIT`.
Use `verify` with the expected archive digest before extraction.

## Next steps for the receiving agent

1. **Agree on the next experiment before starting it.** The owner asked for
   this handoff after reviewing the drafts. The most direct next test is a
   fresh First Light conversation pinned to `39b7609` or its documentation
   successor. Use the updated intake profile and rubric. Require evidence
   that the agent offers and, when accepted, compiles a valid March and an
   invalid two-month example before requesting approval. Observe whether it
   asks for actual dates when the binding schema requires them.
2. **Check authoring and reporting behavior on fresh inputs.** Reuse the
   Quiet Bay and FX profiles if the owner wants a full third round. Record
   whether the core appears in the new readable style, technical validation
   stays auditable in the appendix, and the FX agent proactively states the
   implementation changes before its first approval request. Score unprompted
   behavior separately from any correction after a prompt. Declare if a run
   uses an existing candidate instead of asking an agent to implement a new
   extension. Preserve every retained result without promoting an FX candidate.
3. **Close only demonstrated gaps.** If a new trial omits a material rule or
   invents a typed fact, retain a minimal positive and negative witness and
   target the relevant skill instruction or verification layer. Add a clear
   discriminating settlement example. Keep actual artifact certification,
   independent agreement fidelity, and test availability as separate claims.
   For code changes, use the pinned build, both smokes, focused regressions,
   and the relevant census. Run the frozen release suite on the exact commit
   when preparing a release or when the trial's approval is conditional on it.
4. **Hand the evidence to a research agent when asked.** Start from the two
   evidence indexes and the newest readable controls. Ask the analyst to
   reconstruct the method, results, implementation changes, proof assumptions,
   and limitations from the retained files. Research claims can compare the
   baseline typed gap, successful record-backed calculation, isolated typed
   extension, exact output, and compatibility checks. Report the monthly
   authoring miss and the explanation timing issue as observed findings.
5. **Confirm before external promotion.** Review the local packaging branch
   and any proposed PR or package update with the owner. The retained source
   ZIP evidence is from `a5ff658`. Generate a new verified package from
   the exact committed revision when packaging the readable changes. Treat
   cleanup of old worktrees as a separate operation after checking artifact
   custody and getting authorization for any destructive cleanup.

## Prompt for the next session

> Continue the Screen Participation Language research in
> `C:/TheHaltingSolution/dynamic-domain-lang`. Read `AGENTS.md`, the Lean
> resource index, this handoff, and the testing strategy. The last code
> checkpoint is `39b7609` on the local packaging branch. Preserve earlier
> approval identities, experiment evidence, and isolated FX candidates. Start
> from the owner's next direction. The latest review drafts have independent
> compiler and settlement checks. A fresh conversation trial with the new
> authoring guidance and calendar-month negative control remains to be run.
> Keep English-to-SPL fidelity, source-to-artifact certification, and actual
> execution evidence separate. Avoid `sorry` and custom axioms.
