# Review, certify, and settle an agreement

Run from the project checkout with Python and the Lean version pinned by
`lean-toolchain`. Run `lake build` from that checkout. The
[repository setup](../../../../README.md) describes the project toolchain and
Windows environment. Store participant inputs and generated results in an
agreement workspace outside tracked source files.

## Prepare an exact review

Prepare the English wording or reviewed clause interpretation in `TERMS.md`,
the authored schedule in `SOURCE.spl`, and the resolved link manifest when
using linked policies or validators. Use a new workspace for each revised
review. Choose `series` for the artifact's ordered period loop.

Use the exact approved module revisions in the manifest. The advance recovery
example provides a registry-backed exporter that can serve as a reference.

```text
python -m cases.verification-combinations.link_manifest LINK.json
```

```text
python -m spl_compiler.rights review WORKSPACE TERMS.md SOURCE.spl --mode single
python -m spl_compiler.rights review SERIES_WORKSPACE TERMS.md SOURCE.spl --link LINK.json --mode series
```

Present the review and its returned `review_sha256` to the participant. In
Codex, use absolute Markdown file links such as
`[Reviewed schedule](/C:/work/review/schedule.spl)` on Windows or
`[Reviewed schedule](/work/review/schedule.spl)` on POSIX. Apply the same
link format to the completed `result.json` after reload. For an
optional example, build bindings using the schedule's declared input and opening
types, then run the preview. Repeat for any additional samples the user accepts.
The preview compiles and checks a private candidate and returns a sample outcome.
The settlement workspace still needs explicit approval and compilation.

```text
python -m spl_compiler.rights preview WORKSPACE SAMPLE.json
```

For a single period, use a JSON envelope with `inputs` and `openings`. For a
series, use `periods` as an ordered array of input objects with one initial
`openings` object. Use exact decimal strings or reduced rational objects for
numeric facts and the declared tags for units and currencies. See the pinned
[compiled artifact interface](../../../../docs/spl/general-verification-design.md)
and [advance recovery example](../../../../cases/verification-combinations/README.md).

## Record explicit approval and compile

After the participant explicitly approves the exact reviewed agreement and linked
policy, record the returned digest. The conversation records who authorized it
and what they approved. Skipped or blocked examples remain separate from approval.

```text
python -m spl_compiler.rights approve WORKSPACE REVIEW_SHA256
python -m spl_compiler.rights compile WORKSPACE
```

The default uses the pinned Lean runner for the certified settlement. On Windows
with the native toolchain configured, use `compile WORKSPACE --native` for an
ahead-of-time executable and its build record. Later runs use the engine selected
at compilation. Report the checked artifact identity and its supported inputs
after success. If certification fails, retain the diagnostic and follow
the [compiler repair and extension guide](compiler-changes.md).

## Use accounting inputs

Ask the participant to upload the specific records the schedule requires. Prepare
the bindings from those records using the declared interface. When an upload
requires mapping, keep original IDs and exact values, and resolve unknown
scope, currency, period, or opening state before running.

```text
python -m spl_compiler.rights run WORKSPACE PERIOD.json OUTPUT_DIR
python -m spl_compiler.rights reload OUTPUT_DIR
```

For a successor period, include complete typed `openings` in the new bindings.
Keep the required currency tag for Money and unit tags for dimensional values.
Use the prior completed output and a new output directory.

```text
python -m spl_compiler.rights run WORKSPACE NEXT_PERIOD.json NEXT_OUTPUT_DIR --predecessor PRIOR_OUTPUT_DIR
```

The command verifies a completed predecessor from the same review and certificate
and compares the supplied openings with its complete closing values. The authored
SPL supplies any economic scope and period continuity checks.

Report amounts, relevant closing state, and diagnostics from the reloaded
completed result. For a series, report the relevant periods and the final balance.
Record a blocked result as blocked. Payment issuance is a separate participant
action. Retain the reviewed workspace and completed output for later periods.
