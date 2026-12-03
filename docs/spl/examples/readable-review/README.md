# Readable review examples

These are new review drafts based on the three synthetic conversation trials.
Their financial schedules appear above `Appendix:`. The appendix keeps linked
policies, executable validation, and typed bindings available for review.
The original approved artifacts and their source hashes remain in the trial
evidence.

The proposed bindings syntax has its own design review drafts for
[North Harbor](north-harbor-bindings-draft.md),
[First Light](first-light-bindings-draft.md), and
[Quiet Bay](quiet-bay-bindings-draft.md). Each includes the visible calculation,
automatic checks, typed interfaces, and worked expectations.

The [Readable SPL 2 grammar](../../readable-v2-grammar.md) defines the opt-in
syntax used by [First Light v2](first-light-v2.spl), [Quiet Bay v2](quiet-bay-v2.spl),
and [North Harbor v2](north-harbor-fx-v2.spl). The v2 examples use the same
input fixtures and output interfaces. North Harbor v2 still requires the
isolated typed FX capability.

| Draft | What to review |
| --- | --- |
| [First Light](first-light.spl) | `Report Recipient as Participant Name.` keeps the existing `recipient` output key. `Report Participation.` uses the same phrase for the value and its registered output key. The March example pays USD 0.11. The calendar-month guard rejects a combined March–April submission and a midmonth-to-midmonth period. |
| [Quiet Bay](quiet-bay.spl) | `Check Nonnegative monthly net.` keeps the guard next to the calculation it protects. The series carries USD 10.00 of advance from January and calculates USD 5.00 payable in February. |
| [North Harbor](north-harbor-fx.spl) | The domestic and converted totals, 10% share, and half-even rounding are stated in the main schedule. The directed quote lookup and typed currency conversion are in the bindings. This draft requires the isolated `spl.fx.eur-usd/1` candidate. |

The adjacent `.inputs.json` files contain the synthetic controls. First Light
and Quiet Bay use the existing `money-rounding@1` policy and resolved link
manifest from `spl_compiler.certification.default_link()`. For North Harbor,
use the isolated FX candidate `0e00e079` with the updated `SPL/Readable.lean`
and `spl_compiler/readable.py` dispatchers and their `SPL/ReadableV2.lean`
and `spl_compiler/readable_v2.py` modules. Run a fresh pinned build in that
checkout before certification. Keep the candidate and its results separate
from the approved demo artifacts. In the packaging checkout,
`python -B -m unittest Tests.test_readable_v2` checks both frontends and
certifies the First Light and Quiet Bay comparisons.

Expect North Harbor to retain the original report keys and complete output
for the same input, including USD 150.00 gross and USD 15.00 calculated
royalty. These review copies need their own approval and certificate before
release. [Readable SPL grammar](../../readable-language.md)
