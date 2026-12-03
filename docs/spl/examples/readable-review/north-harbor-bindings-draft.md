# North Harbor participation schedule for Imani Brooks

**Design review draft.** This is the complete proposed schedule and technical
appendix for the fictional North Harbor example. The schedule uses proposed
Readable SPL syntax. The revised draft has yet to be compiled or certified.

## Participation schedule

```spl
Participation Schedule for North Harbor and Imani Brooks

For settlement with Imani Brooks:
  Domestic Receipts are the USD Receipt Feed rows marked Eligible.
  Converted Receipts are the EUR Receipt Feed rows marked Eligible, converted to USD using Exchange Quotes:
    Require exactly one quote effective on Receipt Date.
    Require the selected quote to have a nonempty Quote ID and a nonempty Evidence Reference.
    Require the selected quote to convert from EUR to USD.
    Require its USD per EUR Rate to be positive.
    Convert the original Receipt Amount at that rate, keeping the exact USD Conversion Amount.
    Retain the original receipt, its source currency, and the applied quote with the conversion.

  Eligible USD Settlement Gross is the total Receipt Amount across Domestic Receipts
    plus the total USD Conversion Amount across Converted Receipts.
  Exact Royalty is 10% of Eligible USD Settlement Gross.
  Payable Royalty is Exact Royalty rounded to USD cents using half-even.

  Report Royalty Statement as Agreement, Participant, Pool, Reporting Period,
    Eligible USD Settlement Gross, Exact Royalty, Payable Royalty.
  Report Domestic Receipts.
  Report Converted Receipts.
```

The quote checks apply to eligible EUR receipts. For each such receipt, count
all quotes effective on its date before checking the selected quote. A valid
quote alongside a reversed quote on the same date still blocks the settlement.

USD receipts enter the calculation at face value. EUR receipts enter at their
exact USD conversions. The payout currency is USD. There are no costs,
advances, or balances to carry. The accounting team supplies the complete
batch and its eligibility decisions. The schedule checks the supplied rows.

## Before settlement

This section is part of the schedule. It runs once per reporting period,
after reading the typed inputs and before running the calculation. It checks
the rules in order and stops at the first failure. It runs automatically when
the schedule is executed.

```spl
Before settlement:
  Check every supplied receipt ID across both ledgers, USD first and then EUR:
    Require a nonempty Original Receipt ID.
    Require that Original Receipt ID to appear exactly once across both ledgers.

  Check every supplied receipt, USD first and then EUR:
    Require a nonempty Source Reference.
    Require Receipt Date to fall within the Reporting Period.
```

The checks cover the whole supplied feed, including ineligible rows. Within
each ledger they follow the supplied row order. The reporting period includes
its start date and excludes its end date.

## Technical appendix

The schedule identifier is `NorthHarborImaniBrooksTypedFX`. The proposed
surface lowers through `spl/0.1-draft` to `spl-core/0.1-draft` and uses the
`spl-data/0.1-draft` schema. Typed conversion uses the isolated
`spl.fx.eur-usd/1` feature. The proposed Readable syntax version will be
assigned during implementation.

Names such as `Domestic Receipts`, `Converted Receipts`, and `Exact Royalty`
are declared by their definitions. References resolve to those declarations.
The tables below specify the external input and report interfaces.

### Typed inputs

| Schedule label | Input key | Type |
| --- | --- | --- |
| Agreement | `agreement_id` | `Id<Agreement>` |
| Imani Brooks / Participant | `imani_brooks_id` | `Id<Participant>` |
| Pool | `pool_id` | `Id<Pool>` |
| Reporting Period | `period` | `Period` with `start` and `end` dates |
| USD Receipt Feed | `usd_receipts` | List of USD receipt rows |
| EUR Receipt Feed | `eur_receipts` | List of EUR receipt rows |
| Exchange Quotes | `quotes` | List of quote rows |

| Receipt label | Field key | Type |
| --- | --- | --- |
| Original Receipt ID | `id` | `Text` |
| Source Reference | `source_ref` | `Text` |
| Receipt Date | `receipt_date` | `Date` |
| Receipt Amount | `amount` | `Money<USD>` on USD rows and `Money<EUR>` on EUR rows |
| Eligible | `eligible` | `Bool` |

| Quote label | Field key | Type |
| --- | --- | --- |
| Quote ID | `id` | `Text` |
| Evidence Reference | `evidence_ref` | `Text` |
| Effective Date | `effective_date` | `Date` |
| Source Currency | `from_currency` | `Text` |
| Target Currency | `to_currency` | `Text` |
| USD per EUR Rate | `usd_per_eur` | `Ratio` |

### Public reports

| Report | Output key | Fields |
| --- | --- | --- |
| Royalty Statement | `payable` | Agreement → `agreement_id`, Participant → `participant_id`, Pool → `pool_id`, Reporting Period → `period`, Eligible USD Settlement Gross → `gross`, Exact Royalty → `earned`, Payable Royalty → `payable` |
| Domestic Receipts | `usd_receipts` | Original eligible USD receipt rows in feed order |
| Converted Receipts | `eur_receipt_valuations` | One row per eligible EUR receipt in feed order, with the original `receipt`, `source_currency` of `EUR`, the selected quote in the one-item `applied_quotes` list, and exact USD Conversion Amount in `usd` |

### Blocked settlement diagnostics

| Failed rule | Diagnostic |
| --- | --- |
| Empty receipt ID or source reference | `NH_RECEIPT_PROVENANCE` |
| Duplicate receipt ID within or across the two ledgers | `NH_DUPLICATE_RECEIPT` |
| Receipt date outside the reporting period | `NH_RECEIPT_PERIOD` |
| No same-day quote for an eligible EUR receipt | `NH_FX_QUOTE_UNAVAILABLE` |
| More than one same-day quote for an eligible EUR receipt | `NH_FX_QUOTE_AMBIGUOUS` |
| Empty ID or evidence reference on the selected quote | `FX_QUOTE_EVIDENCE` |
| Selected quote has the wrong direction | `FX_QUOTE_DIRECTION` |
| Selected quote rate is zero or negative | `FX_QUOTE_RATE` |

A failed check blocks the whole settlement with no reports or closing
state. The existing typed conversion also checks the selected quote date
against the receipt date. The same-day selection rule establishes that condition
before the conversion runs.

## Worked review examples

For the supplied synthetic example, EUR 100.00 at 1.10 USD per EUR contributes
USD 110.00. With USD 40.00 in domestic receipts, gross is USD 150.00 and
Imani's royalty is USD 15.00. The EUR receipt alone calculates USD 11.00. A
reversed quote with the same date blocks settlement. These are expectations for
the proposed schedule and match the previously checked technical demo. [Synthetic inputs](north-harbor-fx.inputs.json)
