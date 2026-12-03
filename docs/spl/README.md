# Screen Participation Language design

Start with the [29 November research handoff](session-handoff-2026-11-29.md)
for the current Readable syntax, trial evidence, compiler candidates, and
next steps. Earlier handoffs preserve the decisions and evidence for their
dated checkpoints.

The [Readable SPL bindings proposal](readable-bindings-design.md) explores
compiler-resolved names and visible collection rules for the three demos.
The [Readable SPL 2 grammar](readable-v2-grammar.md) describes the opt-in
implementation and links the executable examples.
The [FX evidence index](fx-experiment-evidence.md) traces the native EUR-to-USD
feature from the original agent trials to integration.
See the [full North Harbor review draft](examples/readable-review/north-harbor-bindings-draft.md)
and the [saved royalties follow-up items](royalties-follow-up.md).

The [26 November session handoff](session-handoff-2026-11-26.md) gives the
next steps for per-contract certification from Readable SPL. The
[testing strategy](testing-strategy.md) records which promises should be
proved and which need participant-facing or deployed-tool tests.
The [certification pilot](certification-pilot.md) implements the first two
authored schedules and links the proof obligations to the deployed checks.
The [implemented feature inventory](release-feature-inventory.md) and
[general verification design](general-verification-design.md) record the
release-wide scope, comparative certificate and period series. The [validation
appendices](../../cases/validation/README.md) provide linkable rules for two
input formats.
The [skill packaging plan](skill-packaging-plan.md) records the future package
features, the certificate release gate, and the compiler repair workflow.
The [source distribution guide](skill-distribution.md) describes the phase-one
package. The [conversation sandbox](../../validation/royalties_skill/README.md)
contains phase-two participant profiles and review criteria.

The [bounded research checkpoint](release-checkpoint-2026-11-25.md) records
the selected release profiles and measured capacity. The
[25 November session handoff](session-handoff-2026-11-25.md) defines the owner's
scope and the inherited integration evidence. Use the
[release reproduction guide](release-reproduction.md) for the frozen regression
and native reserve checks, and the [capacity envelope](capacity-envelope.md)
for the RR03 measurement results.

The earlier [finite completion plan](completion-plan.md) and
[machine-readable backlog](completion-backlog.json) retain detailed engineering
history. The [research](for-royalties-research-agent.md) and
[design](for-language-design-agent.md) notes provide paste-ready external review
requests with exact paths and reading order. Ready work continues while those
specific answers are pending.

Read the [active checkpoint](completion-checkpoint.md) before historical updates
below. It indexes newer financial cohorts, finite interaction tests, measured
trace optimization and the [artifact completion contract](artifact-publication-design.md).

The [atomic variant inventory](c1-coverage.md) records the reviewed finite
semantic scope, separate backend/evidence axes and remaining gaps.
[Live work](active-work.md) records later checkpoints and active jobs.

The explicit [usage-time extension](unit-conversion-implementation.md) is now
integrated: owner-scoped Minute/Hour conversion, versioned IR and old/new state
controls.931 frozen-candidate tests and46 main integration checks pass; this is
not a full latest-corpus release. Native mixed currency remains reserved for the
later tool demonstration. Historical updates below retain their original scope.

[Native method source guidance](native-method-source-guide.md) collects measured
audit-cost lessons without changing financial policy or the readable authoring
target.

The [bounded conformance-validation guide](conformance-validation.md) records
the completed first validation milestone: an executable feature/test matrix,
independent seeded boundary controls, retained replay inputs and native IR
decision observations. All eight generated cases, 14 mapped witness methods and
19 new harness checks pass. Six matrix gaps remain explicit; this supplemental
campaign does not replace the historical kernel baseline or full-suite record.

For session continuity, start with the
[23 November compiler session handoff](session-handoff.md): current branch,
completed work, agent roles, setup, evidence and proposed next steps.

23 November 2026 execution update: the proposed
[Quest two-flow half-even method](../../cases/quest/README.md) now runs through
the existing `0.4.3-dev` kernel and generic canonical registration. Its new
dated [fixture](quest-two-flow-fixture.md), [SPL source](../../cases/quest/charge.spl)
and [readable policy](../../cases/quest/policy.md) retain one full principal
payment and calculate only the additional target-return component. All 34 new
checks passed in one combined run: 20 independent oracle, nine canonical and
five direct execution checks (402.120 seconds). The 86-target build and both
smokes also passed. Baseline additional USD 95.17 and the USD 0.00/USD 0.02
half-even ties are verified without a solver, date-difference builtin or core
extension. All nine review scenarios also pass native IR/generated Lean/reference
comparison and independent exact certificates. The historical
352-check baseline was not rerun or republished for this method. Policy remains
proposed `research_assumption`; monthly/combined liability, partial-payment
rules, Excel operational equivalence and adjacent-domain owner approval remain
unresolved. Existing proof scopes are unchanged.

Implementation continuation, 22 November 2026: K1-K3, generic registered methods
and the disclosed calendar-month extension are executable. The
M1a continuation adds reusable tier/cap/guarantee modules and
[seven ordinary-royalty cases](../../cases/m1/README.md). The M1b feature branch
implements exact `Quantity<U>` and `Rate<U,USD>` values, tagged transport and
dimension-safe state, with `Download` and `UsageMinute` admitted by the finite
`spl.units/1` dictionary. Existing generic type syntax supplies these typed
inputs; no new literal grammar was added. The
[synthetic quantity demo](../../cases/quantities/README.md) checks 100 Download
at USD 1.50/Download, a separately declared 50% share, zero/fractional activity
and actual successor carry. FX remains planned. See
[the dimensional boundary](next-core-semantics.md#m1b-implemented-dimensional-boundary).
The verified local `0.4.3-dev` baseline is on `feature/spl-typed-quantities`,
based on merged `018dde1`. All 352 Python tests passed in one combined run,
along with 16 native suites, the 86-target build and both smokes. All 35 review
paths passed: 24 legacy, four quantity and seven M1a paths. Implementation
identities and source pins remained unchanged through verification. `main` is
unchanged; this is a local baseline record with no GitHub release or push. The
[historical `0.4.2-dev` record](baselines/implementation-0.4.2-dev.json) is preserved.
See the [implementation report](implementation.md),
[fold/function semantics](folds-and-linking.md) and
[module interface](module-interface-v1.md). The ledger's execution update
supersedes its historical 0.3 absence statements for those capabilities.
The full C1 target remains broader. The
[executed calendar-month experiment](extensibility-experiment.md) preserves the
frozen E0 baseline, supplied-date workaround, corrected reproduction archive and
E1 API change. The [current demo instructions](implementation.md) calculate
statements and closing state for the original 15 registered runs, six
original/readable legacy runs, three direct mechanisms and the separate seven
M1a runs.

Run the quantity review from the repository root with the pinned Python setup:

```powershell
python scripts/quantity_demo.py
```

All four demo cases passed native/generated comparison and independent
financial controls. This evidence does not extend the scalar proof scope or
establish contract approval; see the case README for focused verification and
remaining limits.

Initial design draft 0.1 · 15 November 2026

22 November extension-selection update: read the
[independent DYN-02 assessment](dyn02-design-answer.md) and its
[targeted follow-ups](dyn02-research-followups.md). The research recommendation
has been incorporated; no necessary new core capability is selected. The current
`0.4.3-dev` source/kernel must be assessed directly rather than inferring a
gap from the older 21 November conformance snapshot or an absent builtin name.

The subsequent targeted research response is now reconciled into a
[compact Quest input/output fixture](quest-two-flow-fixture.md): proposed
ACT/365 mathematical target, half-even charge rounding, one obligation/full
payment, original date/calendar lineage and separate unresolved monthly
liability. The prior half-away probe does not establish half-even tie behavior.

Feature-coverage design update · 21 November 2026. Start the next compiler
iteration with the [LD-02 release decision](release-scope-ld02.md),
[source-audited conformance ledger](conformance-ledger.md),
[next core semantics](next-core-semantics.md) and
[reusable policy/module boundary](policy-modules.md).
The target is broad royalty/participation calculation coverage through a finite
release scope. This update specifies gaps and extensions; it does not implement
them or establish parity with a vendor suite. The
[vendor evidence inventory](vendor-feature-evidence.md) distinguishes documented
mechanics from advertised features. The user has supplied the RR-03 response;
use its [integrated benchmark/workload handoff](rr03-response-integration.md),
not a repeat of the [original request](research-request-rr03.md).
The separately confirmed goal of compiler dynamicity now has a
[frozen-baseline extension experiment](extensibility-experiment.md), including
a deliberately reserved capability candidate and honest extension classifications.

Research-integrated revision · 20 November 2026. **Compiler work can start.**
Implementation update: the native Lean compiler runs the bounded SV/RQ-07/LG
schedules. See [implementation and demo instructions](implementation.md) and
the [content-pinned baseline](implementation-baseline.json) for actual mapped
outputs, coverage and remaining work. Full verification is deferred until after
the demo.

The readability iteration adds [contract-facing sources](readable-language.md),
whole-program type-annotated IR with defensive validation, and independent native
IR interpretation/audit DAGs. See [the phased plan](development-plan.md) and
[implementation questions](implementation-questions.md). Original sources remain
executable regression inputs.

Begin with the [current compiler handoff](compiler-handoff.md), which records
the selected synthetic policies, concrete fixture checkpoints, implementation
order and remaining evidence gates. The original draft is not a frozen release.

The latest four follow-up answers confirm that work can proceed. The handoff
now distinguishes prepared reviewer outreach from completed review and a written
RQ-07 mapping specification from an actual mapped run. LG-01's date guard is
corrected to require hurdle attainment **strictly before** the period start;
equal-start attainment remains outside this synthetic baseline. SV-01 and LG-01
calculated payable stay $18,000 and $35 under their stated preconditions.

SPL describes a participation calculation in controlled contract language and
lowers it to an immutable typed core, then to a pure Lean 4 calculation. This
package proposes the first language and compiler contract. It is intended to
change as the compiler and sourced cases reveal problems. The broader draft
extends beyond the bounded implementation; execution does not establish that a
contract interpretation has been approved.

## Read the design

| Document | Purpose |
| --- | --- |
| [Quest two-flow fixture](quest-two-flow-fixture.md) and [execution guide](../../cases/quest/README.md) | Proposed synthetic acceptance contract and executed half-even method, original-fact lineage, exact certificates and remaining authority limits |
| [DYN-02 design answer](dyn02-design-answer.md) | Independent candidate assessment, exact rounding evidence and unchanged-compiler encoding gate |
| [DYN-02 targeted follow-ups](dyn02-research-followups.md) | Required output/rounding/flow decisions before selecting a necessary extension |
| [RR-03 response integration](rr03-response-integration.md) | Adopted R1 priorities, Angel/MQP/optional Roundlake cases and unmeasured workload brackets |
| [Extensibility experiment](extensibility-experiment.md) | Deliberate gaps, baseline freeze, unchanged encoding attempt and smallest extension |
| [LD-02 next release](release-scope-ld02.md) | Proposed C1 method families, priorities, finite deferred list and acceptance |
| [Conformance ledger](conformance-ledger.md) | Current source-backed compiler versus canonical support, gaps and witnesses |
| [Next core semantics](next-core-semantics.md) | Precise priority selection, tuple-key maps, grouping/joins and ordered folds |
| [Policy/module boundary](policy-modules.md) | Reusable typed interfaces, pure methods, registration and versioned run bindings |
| [Vendor feature evidence](vendor-feature-evidence.md) | Dated primary-source inventory with evidence strength and synthetic discriminators |
| [RR-03 original request and disposition](research-request-rr03.md) | Answered research request; targeted remaining evidence gates only |
| [Language design implementation answers](implementation-answers.md) | LD-01 authoring/binding boundary, visibility refinements and research handoff |
| [Current compiler handoff](compiler-handoff.md) | Research-integrated decisions, first executable slice and acceptance checkpoints |
| [Language reference](language-reference.md) | Controlled syntax, typing, economic rules and two development schedules |
| [Core and compilation](core-and-compilation.md) | Independent core semantics, lowering, Lean generation and verification boundary |
| [Data and run contract](data-and-run-contract.md) | Canonical records, exact encodings, validation, manifests, results and audit |
| [Requirements and validation](requirements-and-validation.md) | Requirement and clause coverage, independent expected calculations, implementation gates |
| [Original research questions](research-questions.md) | Historical ten-question brief; answered by the research response index |
| [Remaining follow-ups](research-followups.md) | Narrow evidence, review and evaluation requests after the responses |

The reference governs surface syntax; the core document governs primitive
evaluation; the data contract governs interchange and run eligibility. The
validation document records coverage and expected examples, not extra language
operators. Any conflict is a draft defect to resolve before freezing a version.
The 21 November documents refine the next proposed feature scope and operator
semantics, while the current implementation report/baseline identifies what
actually runs. Proposed snippets are not executable grammar until implemented.
Earlier case policies and 18,000/18,000/35 baselines remain regression inputs;
RR-01/RR-02's adopted synthetic answers are not reopened by RR-03.
All policies introduced by this package are proposals unless a case record links
an actual review or approval. A synthetic fixture selects a research policy; it
does not establish industry practice or full contract coverage.

## Architecture and decisions

```text
Versioned evidence and interpretation -----> reviewed SPL schedule
                                                     |
                                       parse / resolve / type-check
                                                     |
                                         typed immutable core
                                          /                  \
                               reference evaluation       Lean emission
                                                              |
                                                         Lake build
                                                              |
Raw source -> versioned adapter -> validated facts + opening state
                                          \                  /
                                            pure settlement
                                                  |
                               statement / closing state / trace
```

The generated function has no clock, file paths, network access or implicit
prior state. A wrapper supplies versioned facts, parameters and opening balances.
Relations and records are convenient typed views over finite data; lists, maps,
exact numbers and total operations keep the core implementable. Order is explicit
only where it affects economics or observable explanations. Binary floats are
excluded from financial arithmetic in this draft.

The first case is the bounded Skouras–Ventura pilot. Its expected result is
$33,000 earned, $15,000 recovered and $18,000 payable. The second case explores
the selected Lionsgate derivative-work branch structure: different threshold
and payout bases, rolling state, greater-of and reserves. Missing definitions
remain visible as case inputs or research gaps. Neither example claims a
historical replay or complete agreement coverage.

The research update adds three important constraints. LG-01 requires an explicit
broader Contingent Participation Hurdle attestation, independently scoped
work-level gate evidence and a supplied crossed-net worksheet. Two gate endpoint
totals cannot establish that a gate remained clear throughout a period. A
contractual basis-stage video-return reserve remains distinct from the draft's
synthetic post-earnings holdback.

The supplied RQ-07 package now provides a shareable synthetic invoice/bank/
application/cost/funding-to-statement example with the same $18,000 result.
It uses GL posting dates for costs because incurred dates are absent; retain it
as a separately named profile rather than relabeling posting dates as incurred.
The package needs a versioned adapter and canonical schema validation.

Initial compiler implementation should start with the Skouras vertical slice;
the full draft is a target specification, not a demand to implement every
operator immediately. Unsupported constructs must produce diagnostics. The
Lionsgate slice follows when its policy inputs are fixed and independently
calculated. A specification change prompted by implementation should update
the affected reference, schema, expected results and decision record together.

## Sources and evidence limits

The local research root is
`C:\Projects\Film_TV_participation_dynamic_DSL\ResearchAgent\documents`.
Keep these source documents outside Git under the repository storage policy.
The following SHA-256 digests identify the supplied baseline inspected for this
draft. They identify bytes, not correctness or approval. Paths differ on other
workstations.

| Source | SHA-256 |
| --- | --- |
| `Language_Design_Requirements.md` | `01DCB1878F53884E883E4559B15E0E956E8D20DD16DB69AD7DF4E07E850CD687` |
| `Screen_Participation_Language_Research_Plan.docx` | `6D8B0619C152708FC040E4CE9FA146FA538B73CF6BE73FF821B90ED925B040F1` |
| `Compiled_Language_Testing_Guide.md` | `38DF61AB16EE0E4640870B4987047ACB2E3A3AEDAC7DDE319533055F2C1A766E` |
| `Rights_and_Royalty_Accounting_Industry_Reference.md` | `F1058FD365B6CF797C06F93F0AB4330340094A737644C6E0792EE8DE9F74AF82` |
| `Curve_Lite_Workflow_Research_Notes.md` | `3A8B3A58EAC808F6F9A99B49B6EEBD7CBAE0BF53F7DFB028B2ED43197F85AA00` |
| `Curve_Lite_Synthetic_Workflow_Test.md` | `0F05B266A1D8B145B1BC5BBA88069EF5DE8C7D0790D14C7524A83559171A09F8` |

The research plan supplies the architecture and experimental aims; the
requirements supply R-01 through R-10 and the current bounded case policies.
Supporting industry and Curve material supplies interface and workflow evidence.
Vendor behavior does not determine film-contract interpretation. This design
uses the supplied research; it does not claim a new legal-source review or
recheck of current vendor offerings. Exact clause definitions, attachments,
redactions and review gaps are requests in the research brief.

### Research response baseline

The current response is `SPL_Research_Responses.md` in that external research
directory, dated 16 November with a 19 November verification. Its reviewed
SHA-256 is `CD0080CA24251870CB95B165BA5076F5F38348F68CEAE9B9703AD4FD218F0F0E`.
The source index links its detailed development evidence and fixtures. Read
`SPL_RQ07_Accounting_Package.md` and the package under
`ResearchAgent/fixtures/screen-accounting-package/` for adapter implementation.
Preserve their original byte digests separately from normalized outputs.

| Response topics | Current disposition for engineering |
| --- | --- |
| RQ-01/02 Skouras | Branch formulas and funding distinction supported by research; use bounded eligible costs and supplied prepayment, not inferred historical treatment |
| RQ-03/04 Lionsgate | Separate all-title hurdle, per-work gate, video proxy and crossed net; offset/floor/holdback remain explicit synthetic policies; basis reserve recognition remains open |
| RQ-05/06 Dates, numbers and corrections | Exact arithmetic retained; monetary/date/correction choices are named scenario policies; ratio precision is separately scoped |
| RQ-07 Accounting package | Source/demo reconciles; implementation report now supplies mapped artifacts and runs; accountant review and schema freeze remain open |
| RQ-08 Reader review | November 15 arithmetic checked; November 20 targeted request prepared but not sent; DOC-01 partial, no revised-draft approval |
| RQ-09 Holdout | Ilshin provisional; evaluator/access owner and participant attestations pending; restricted package identity/readiness unconfirmed |
| RQ-10 Vendor boundary | Sufficient to defer integration; require a named consumer and exact permitted schemas before implementing an adapter |

The responses supersede unanswered status in the original question brief.
They do not convert simulated fixture approvals into actual domain approval.
The latest user-supplied follow-up answers and the shared reviewer/custody
sections of `SPL_RQ08_RQ09_Review_Protocol.md` refine those statuses. The original
response digest above still identifies the original response, not these later
answers or a new reviewed specification artifact. Recompute draft digests after
the strict-date correction when forwarding the prepared reviewer request.
No new legal-source verification or private vendor experiment was performed by
this design update. Do not read withheld evaluation details to build development
features; use only the disclosed allocation/access protocol until freeze.

## Repository and compiler handoff

The pinned toolchain is Lean 4.35.0. Start with the existing
[repository setup](../../README.md) and [local Lean references](../lean-resources.md).
Keep the current toy source/runtime/proof and smoke example recognizable as
infrastructure while adding the real language. Proposed future modules are:

| Area | Proposed location and responsibility |
| --- | --- |
| Syntax and checking | `Participation/SPL/`: parser, names, scopes, diagnostics and typed elaboration |
| Core specification | `Participation/Core/`: types, expressions, validation and reference evaluator |
| Lowering and emission | `Participation/Compiler/`: surface lowering and Lean source generation |
| Target runtime | Extend `Participation/Runtime.lean` into modules as needed; exact arithmetic and pure collections |
| Generated cases | Small reproducible modules in `Generated/`; large outputs outside Git |
| Checks and cases | Small public/synthetic fixtures and expected results in future `Tests/` and `cases/` subdirectories |
| Proofs | Scoped new theorems under `Participation/Proofs/`; preserve the toy theorem's limited claim |

These are proposed paths, not existing functionality. A file such as
`Participation/Compiler.lean` can coexist with a `Participation/Compiler/`
directory. Do not replace the toy proof with an unproved participation claim.
No `sorry` or custom axioms are acceptable substitutes for correctness.

Before implementing a slice, record a decision with ID, motivating fixture,
alternatives, chosen draft policy, affected versions and validation evidence.
Then implement independent expected calculations, core evaluation, surface
lowering, Lean emission and end-to-end interchange. Run `lake build`,
`lake exe smoke` and relevant new checks after code changes. Documentation-only
work should check cross-document consistency and links; it does not establish
executable conformance.

Before a held-out exercise, freeze surface/core/schema versions, case-family
split, source digests, policies, build identity, inputs and expected outputs.
Classify a new provision as parameter change, method over existing operations,
surface abstraction, or core extension based on an actual frozen-language
attempt. Because Lionsgate derivative work is used for development, Lionsgate
distribution cannot be advertised as a family-disjoint held-out case. Choose
an independently reserved family and record any prior exposure honestly.

## Original implementation sequence

These were the initial handoff steps. SV, mapped RQ-07, explicit-precondition LG,
the named accounting mechanisms and reusable kernel now execute. Continue from
the [current implementation report](implementation.md),
[C1 release plan](release-scope-ld02.md) and execution update in the
[conformance ledger](conformance-ledger.md); do not treat the historical sequence
below as unimplemented work.

1. Follow the compiler handoff to implement the bounded SV slice now, recording
   supported operators, case profiles, policy IDs and source/specification digests.
2. Adapt RQ-07 through the canonical boundary; complete machine-readable schemas,
   independent expected outputs and the receipt-to-statement run.
3. Complete the narrow follow-ups and outstanding reader/accountant tasks in
   parallel; those gate broader coverage and approval, not this synthetic start.
4. Add LG with its explicit preconditions, then corrections and separately scoped
   reserves; revise specifications with implementation evidence before freezing.

The original documentation-only delivery contained no compiler. The subsequent
bounded implementation, mapped outputs and current limits are recorded in
[implementation.md](implementation.md); a production schema and complete
participation compiler proof are not claimed.
