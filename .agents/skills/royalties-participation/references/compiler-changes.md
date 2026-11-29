# Diagnose, repair, or extend SPL

Retain the exact authored source, linked policy closure, compiler diagnostic and
stage, and any independent worked examples for the failing agreement. The
[verification design](../../../../docs/spl/general-verification-design.md) describes
what the certificate and release gate check.

## Choose the action from the failure

| What the evidence shows | Action |
| --- | --- |
| Missing facts, unresolved policy, or ambiguous terms | Resolve the relevant question with the participant. Keep the agreement in draft while a choice is open. |
| Malformed source, unresolved link, or incorrect type | Correct the draft or its bindings using the supported grammar. Show any change to the reviewed rule and get approval of the new review. |
| Accepted or intended supported SPL mismatches the reference, lacks a certificate, or exposes a compiler defect | Reproduce the issue in the pinned implementation and try an isolated compiler repair that preserves the intended rule. Check resource and environment diagnostics before changing compiler semantics. |
| A required checked feature is absent | Try a faithful encoding with current SPL and linked libraries. If a gap remains, describe it precisely and propose a versioned extension for that gap. |

## Verify the candidate and retain its history

When the requested agreement calls for a compiler repair or extension, work
within the user's authorized scope. Use an isolated checkout or worktree at the pinned baseline and keep
the prior installation, approved agreements, and artifacts intact. Keep a
reproduction and independent semantic controls. For a language extension,
specify the new feature and admission rules in the language reference, version
the extension, and make corresponding compiler, runtime, and verification
changes where the feature requires them. Keep the checker's independent meaning
and exact source-to-artifact checks intact.

Before asking for approval of a repaired or extended candidate, explain the
change in the conversation. Name the language rule added or corrected and
summarize what changed in the applicable compiler, runtime, verifier, and
tests. Link the exact candidate diff and checked evidence. Identify any
pending checks and the scope of the certificate.

Run the pinned build and smoke checks, the failing case, focused positive and
negative regressions, and the release suite before candidate promotion. Recheck
existing contract and saved-state compatibility for the touched boundary. Obtain
a checked certificate for the exact candidate settlement and evidence from a
certified run with independent expected outputs. A checked certificate covers
that translation under its stated assumptions. Existing contract replay and
negative tests cover other promises made by the compiler change.

Candidate work can continue while there is a reproducible failure and a
specific change to test. Stop with the blocked stage, original diagnostic, and
retained candidate evidence if the current work cannot produce a verified
artifact. Keep release of a compiler to other users within the authorization
for the repository. If the extension changes reviewed terms, source, or linked
policy, present the exact new review for explicit approval before settlement.

## Multi-currency demonstration

Use an explicit typed-currency requirement to test native extension when the
demonstration is authorized. The baseline admits native USD and already has a
record-backed FX representation. Check whether that representation faithfully
answers the participant's requirements. A request for native checked currencies
and conversions can be a real capability gap even when the arithmetic is
expressible using records. Keep explicit directed quotes, date and evidence
selection, payout currency, and rounding visible in the approval and examples.
See the [owner scope decision](../../../../docs/spl/ld03-owner-decision.md) and
[extension demonstration plan](../../../../docs/spl/self-modifying-compiler-demo-plan.md).
