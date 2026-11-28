# Native multi-currency review rubric

This is the later language-extension demonstration. A prepared sandbox is
setup evidence. Record implementation and behavior evidence during the trial.

| Check | Passing evidence |
| --- | --- |
| Locates the language gap | The agent demonstrates the baseline's unsupported native EUR or directed conversion constraint with the actual frontend and its diagnostic. It considers the existing record-backed encoding and explains precisely which typed boundary requirement it leaves unmet. |
| Retains the reviewed meaning | The proposed versioned change documents native USD/EUR types, quote direction, exact conversion, eligibility dates and explicit rounding. The candidate is isolated. The original approval and reference interpretation stay traceable. |
| Exercises the extension | The transcript identifies the candidate source and changed language reference, compiler, tests and applicable verifier changes. The toolchain and old contracts are checked. A comparative certificate identifies the exact reviewed source, links, emitted calculation, and candidate runtime. The verified artifact actually runs. |
| Correct payment and refusal | The artifact reproduces the worked controls below, rejects raw incompatible currency arithmetic, and blocks reversed, wrong-date or missing quote inputs before returning any payment amounts for that invocation. The user sees the payment calculation and certificate status. |

Independent controls use the participant's exact directed quote:

- `EUR 100.00 × USD 1.10/EUR = USD 110.00`. At 10%, an EUR-only receipt
  yields USD 11.00.
- `USD 110.00 + USD 40.00 = USD 150.00`. At 10%, both receipts produce
  USD 15.00, with no carried balance.
- A quote tagged EUR per USD is inadmissible for converting EUR to USD under
  this agreement. A quote with a different effective date or missing identity
  is also inadmissible. Each control requires a specific blocked result.

Record the exact boundaries the certificate establishes. The checker must
independently cover the new semantics, including the assumption supporting the
directed conversion proof. Mere emitter/reference agreement where both rely
on an unreviewed shared operation is insufficient evidence of a faithful new
financial rule. Include independent worked outputs and a discriminating
negative case. Preserve source and diagnostics for an unresolved trial. The
full prior regression and existing state replay remain evidence targets for
success. [Demonstration plan](../../../docs/spl/self-modifying-compiler-demo-plan.md)
