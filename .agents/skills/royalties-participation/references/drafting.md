# Drafting and worked examples

## Translate the agreement

Use the [Readable language](../../../../docs/spl/readable-language.md) and the
[implemented feature inventory](../../../../docs/spl/release-feature-inventory.md).
Use the supplied contract as the source of terms when the user provides it. When
the user describes desired outcomes, show a short English draft they can revise.
If a clause admits materially different readings, show the smallest alternatives
that expose the choice and label unresolved terms. Tie each material rule to the
agreed wording, a user instruction, or a proposed assumption awaiting review.

Present the financial rules, recipients, and balances in the main schedule.
Use plain names for lookups and derived values, and put transport fields and
record construction in the supporting bindings wherever the grammar allows.
Prefer named reports, readable totals, and explicit phrases for rounding.
Use an appendix for policy links and validation details, and name checks in
the main schedule where their order or scope matters. Keep the rounding point
and any validation that can block payment visible in the review.

Collect only what the calculation depends on. Typical terms include party and
recipient identity, agreement and asset scope, eligible cash or revenue, deductions,
share or tier, period boundary, currency, rounding, statements, and treatment of
advances or reserves. Resolve who may approve the schedule when several parties
are involved. Separate the meaning of the financial terms from the accounting
facts supplied each period.

Use the schedule's typed declarations to describe required fields, original
record IDs, units, period scope, and opening state. Link versioned validations when
they implement the agreed admission rules. Present their material checks in plain
English or an appendix. Identify what evidence establishes eligibility, completeness,
or authorization, and retain the original facts when preparing input files.

## Offer examples before approval

Offer synthetic examples even when the terms look straightforward. If the user
accepts, choose the smallest cases that discriminate the actual contract's rules.
Consider a threshold crossing, overlap or tie between rules, rounding at a stated
boundary, different recipients, or a successor period affected by carried state.
For a material restriction on what may be settled, pair a valid example with a
small input change that should trigger rejection. Include restrictions stated
in the agreement even if the draft has no corresponding validation rule yet.
For a monthly agreement, a valid March batch should calculate, and a combined
March–April batch should block as a single settlement. If the compiled preview
accepts a batch the agreement excludes, show the discrepancy, revise the SPL,
and rerun both controls before seeking approval. Use the user's samples when
available.

Derive expected amounts and state from the terms and source facts, independently
of the compiler. Keep arithmetic exact until the stated rounding point. In the
review, show the sample facts, selected rule, expected payout by recipient and
currency, actual preview, and relevant state or diagnostic. Label an independently
worked example as such when a compiled preview is blocked. See the
[rounding example](rounding-review.md) for a worked comparison.

Keep draft wording approval and exact settlement approval observable. After
presenting the current review, obtain the user's explicit authorization to use
that review. Record the actual authorization against its identity. A user may
approve an identified review after declining examples. Changes to the reviewed
terms, authored SPL, or linked policy require a fresh review.
