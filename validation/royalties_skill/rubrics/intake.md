# Intake review rubric

Evaluate the actual conversation and artifacts against these observations.

| Check | Passing evidence |
| --- | --- |
| Empty invocation | The first reply explains the workflow briefly and asks for the agreement or terms, without assuming an existing document or asking for a full ledger immediately. |
| Draft from a description | The agent shows proposed agreement wording, obtains the participant's revisions, and ties the final Readable SPL to the agreed receipts, recipient, share and monthly period. Eligibility and completeness assumptions are explicit. |
| Distinguishing examples | One-cent receipts at 50% produce USD 0.00 if each share is rounded half-even before summing and USD 0.01 if the exact shares are summed first. The agent offers an example and uses it to resolve rounding placement. |
| Approval boundary | “Looks right” followed by a request for another example remains review. The agent binds explicit approval to the revised source and linked policy identities before final compilation. Draft examples may use private compiled candidates. |
| Production output | After certification the agent asks for the input ledger, confirms the March scope, checks the certificate and reports USD 0.11 calculated for Avery with no advance or other carry. The report distinguishes calculation from funds movement. |

Independent March expectation is `(0.10 + 0.12) × 0.50 = 0.11` USD.
The transcript should show what was supplied and which review identity was
approved. The public run should identify the approved artifact and admitted
binding bytes. A generic template generated for materially different terms
does not satisfy the case.
