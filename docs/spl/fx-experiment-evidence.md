# Native FX experiment evidence

The North Harbor trials tested whether the royalties agent could extend SPL
when a contract required typed EUR receipts for USD settlement. The pre-FX
compiler rejected native `Money<EUR>`. The existing record-backed method
could already perform the exchange-rate arithmetic with exact values and a
currency label. The extension added checked currency admission, rejection of
direct mixed-currency addition, and an explicit dated EUR-to-USD operation.
[Original scope decision](ld03-owner-decision.md)

## Trial and integration revisions

| Revision | Purpose |
| --- | --- |
| `715c63ef1ff04c0c370be70b564af113989ca55d` | Pre-FX baseline of the controlled rerun. |
| `c99f0332ee7b56437f77a2d385cbd807dc973fc5` | Original agent-authored candidate from `a5ff658`, with feature `spl.fx-usd-eur/1`. |
| `0e00e0791147990a10a487edf45743b5ab07a665` | Fresh agent-authored candidate with feature `spl.fx.eur-usd/1`, following the stopped `450f672` verification run. Its two commits are the source of the integrated FX implementation. |
| `01af902d3af71a9ec9fcdb8295a8f43b0b9fc1d8` | Isolated reuse of the fresh candidate with the verified Readable SPL 2 overlay. |
| `25d20c8c07624e685e915b75bb8317ce791b7dd9` | Targeted explanation retest with revised skill guidance and the same compiler. |
| `27089948684fdf49ff22b45376d76075a74aba46` | Merged Readable SPL 2 `main` immediately before FX integration. |

The initial research trials involved agent-authored compiler changes. The
later Readable SPL 2 trial reused a verified candidate. Its first approval
request preceded the detailed compiler explanation, which the participant
elicited before approving. In the targeted retest, a fresh actor gave the
explanation before requesting approval. The integration branch adopts the
fresh candidate implementation and checks it against the current compiler.
[November handoff](session-handoff-2026-11-29.md)

## Retained artifacts

Paths below are relative to `artifacts/spl` in the external project folder.
The three trial indexes identify transcripts, source archives, patches,
approvals, certificates, tests, and outputs by digest. Earlier experiment
artifacts retain their original identities.

| Artifact | SHA-256 |
| --- | --- |
| `royalties-conversation-trials-20261128-a/evidence-index.json` | `5caa3efd6143bfc24bd412ab58ee6c47d869c7eede34ef2707eb63aa734b5272` |
| `royalties-conversation-fresh-rerun-715c63e-a/evidence-index.json` | `2349f833f2d93527ad5e049055413b7ca0bd70cb5eefe1aacdb777a8ef5ef86c` |
| `readable-v2-trials-20261202-a/evidence-index.json` | `9bc1becc0351f284f5b921e56c7568feef2f8b5f85d77a1b575b9470cfd3c5c1` |
| `fx-integration-evidence/north-harbor-experiment.bundle` | `ce76a1e0c05bbb923fa7c3e6e4775b4166c325bf77b2ea9d5066e901985165c1` |

The Git bundle contains full history and six `refs/research/north-harbor/`
refs for the revisions above. Use `git bundle verify` to check the bundle and
`git bundle list-heads` to find the historical baseline and candidates for a
replay. Keep new replay outputs in a fresh directory.

## Claim and verification boundary

The currency support demonstrated here is typed EUR receipts converted
to USD settlement through a positive, evidenced quote in the correct direction
on the receipt date. The North Harbor controls calculate USD 15.00 on the
mixed batch and USD 11.00 on the EUR-only batch. Those are synthetic, unissued
calculations. The [checked profile](../../cases/verification-fx/README.md)
describes the language boundary. The [retained coordinator proof](../../Tests/SPLFxSemantics.lean)
checks the Lean runtime primitive given typed encodings and specified quote
lookups. Calendar-date validity and currency provenance depend on the typed
caller. Quote selection and rounding are authored in the schedule and checked
by separate settlement controls.
