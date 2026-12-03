# Quiet Bay monthly participation and advance recovery

**Design review draft.** This synthetic schedule uses the proposed Readable SPL
syntax. Riley Chen earns 25% of monthly net receipts. An advance of USD 30.00
is recovered from Riley's rounded monthly share, up to the outstanding balance.

## Participation schedule

```spl
Participation Schedule for Quiet Bay Monthly Participation

Admitted Receipt Rows are Receipt Feed rows for the Asset marked Eligible.
Admitted Posted Cost Rows are Cost Feed rows for the Asset marked Allowed and Posted
  with a present and nonempty Documentation Reference.

Require every Receipt Date in Admitted Receipt Rows to fall within Reporting Period.
Require every Posting Date in Admitted Posted Cost Rows to fall within Reporting Period.
Require Original Fact IDs to be unique within Admitted Receipt Rows.
Require Original Fact IDs to be unique within Admitted Posted Cost Rows.

Eligible Receipts are the total Receipt Amount across Admitted Receipt Rows.
Allowed Posted Costs are the total Posted Cost Amount across Admitted Posted Cost Rows.
Monthly Net is Eligible Receipts less Allowed Posted Costs.
Require Monthly Net to be at least USD 0.00.

For settlement with Riley Chen:
  Exact Share is 25% of Monthly Net.
  Rounded Share is Exact Share rounded to USD cents using half-even under USD Rounding Policy.
  Advance Recovery is the lesser of Rounded Share and Opening Advance.
  Payable Amount is Rounded Share less Advance Recovery.
  Remaining Advance is Opening Advance less Advance Recovery.

  Closing Recovery Ledger keeps the opening Agreement, Participant, and Asset,
    sets Next Period Start to the end of Reporting Period, and carries Remaining Advance.
  Report Participation Statement as Agreement, Participant, Asset, Reporting Period,
    Monthly Net, Rounded Share, Advance Recovery, Payable Amount, Remaining Advance.
```

Typed input admission applies to every supplied row. The date and uniqueness
checks apply to the admitted rows after filtering. IDs are checked separately
in each admitted ledger. The reporting period includes its start and excludes
its end. The closing ledger supplies the next period's opening ledger in an
ordered series.

## Before settlement

These rules run in order for each period using the supplied scope and the
period's opening ledger. A failed rule blocks settlement before the share is
calculated.

```spl
Before settlement:
  Require Reporting Period to start on the opening ledger's Next Period Start.
  Require Reporting Period to start Month Index calendar months after January 1, 2026
    and to end on the first day of the following month.
  Require the opening ledger's Agreement, Participant, and Asset to match the settlement scope.
  Require Opening Advance to be at least USD 0.00.
  When Reporting Period starts on January 1, 2026, require Opening Advance to equal USD 30.00.
```

## Technical appendix

`QuietBayMonthlyParticipation` uses the existing `money-rounding@1` policy.
USD Rounding Policy refers to the `round` export, linked as `round_usd`.

| Input or opening | Key and fields |
| --- | --- |
| Settlement Scope | `scope` with Agreement (`agreement_id`, `Id<Agreement>`), Riley Chen / Participant (`participant_id`, `Id<Participant>`), Asset (`asset_id`, `Id<Asset>`), Reporting Period (`period`, `Period`), and Month Index (`month_index`, `Nat`) |
| Receipt Feed | `receipts` as a list with Original Fact ID (`fact_id`, `Id<Fact>`), Asset (`asset_id`, `Id<Asset>`), Receipt Date (`receipt_date`, `Date`), Receipt Amount (`amount`, `Money<USD>`), and Eligible (`eligible`, `Bool`) |
| Cost Feed | `costs` as a list with Original Fact ID (`fact_id`, `Id<Fact>`), Asset (`asset_id`, `Id<Asset>`), Posting Date (`posting_date`, `Date`), Posted Cost Amount (`amount`, `Money<USD>`), Allowed (`allowed`, `Bool`), Posted (`posted`, `Bool`), and Documentation Reference (`documentation_ref`, `Option<Text>`) |
| Recovery Ledger | opening and closing `ledger` under `quiet-bay/advance-recovery`, with Agreement, Participant, and Asset keyed and typed as in the scope, Next Period Start (`next_start`, `Date`), and balance (`balance`, `Money<USD>`) |

Opening Advance is the opening ledger's `balance`. Remaining Advance becomes
the closing ledger's `balance`. The Participation Statement uses output key
`participation`. Its fields in report order are `agreement_id`,
`participant_id`, `asset_id`, `period`, `net`, `share`, `recovery`, `payable`,
and `closing_advance`.

| Check in written order | Diagnostic |
| --- | --- |
| Prior close date | `ADVANCE_PERIOD_DISCONTINUITY` |
| Anchored calendar month | `INVALID_MONTH_BOUNDARY` |
| Agreement, participant, and asset match | `ADVANCE_SCOPE_MISMATCH` |
| Nonnegative opening advance | `ADVANCE_NEGATIVE_OPENING` |
| January opening amount | `JANUARY_OPENING_ADVANCE_MISMATCH` |
| Admitted receipt date | `RECEIPT_OUTSIDE_PERIOD` |
| Admitted cost posting date | `POSTING_COST_OUTSIDE_PERIOD` |
| Admitted receipt IDs | `RECEIPT_DUPLICATE_FACT_ID` |
| Admitted cost IDs | `POSTING_COST_DUPLICATE_FACT_ID` |
| Nonnegative monthly net | `NEGATIVE_NET` |

## Worked review examples

January net is USD 80.00. The USD 20.00 share goes entirely to recovery,
leaving USD 10.00 to carry and USD 0.00 payable. February net is USD 60.00.
The USD 15.00 share recovers the last USD 10.00, leaving **USD 5.00 payable**
and zero advance balance. If February's admitted costs exceed its eligible
receipts, the negative net blocks the entire series. [Synthetic inputs](quiet-bay.inputs.json)
