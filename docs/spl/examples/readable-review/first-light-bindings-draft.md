# First Light monthly digital rental participation

**Design review draft.** This synthetic schedule uses the proposed Readable SPL
syntax. Avery Reed receives 50% of eligible USD digital rental receipts for
each calendar month. There are no deductions or balances to carry.

## Participation schedule

```spl
Participation Schedule for First Light Monthly Digital Rentals

Eligible Receipts are the total Rental Amount across Rental Ledger.
Exact Share is 50% of Eligible Receipts.
Participation is Exact Share rounded to USD cents using half-even under USD Rounding Policy.

Report Recipient as "Avery Reed".
Report Period as Reporting Period.
Report Original Receipt IDs as the Original Receipt IDs from Rental Ledger in supplied order.
Report Eligible Receipts.
Report Exact Share.
Report Participation.
```

The entire supplied ledger is expected to contain eligible receipts. The
period is inclusive of its start and exclusive of its end.

## Before settlement

The schedule runs these checks in order after typed input admission. A failed
check blocks the batch and produces no reports.

```spl
Before settlement:
  Require Reporting Period to cover exactly one calendar month.
  Require Ledger Completeness to be confirmed.
  Require a nonempty Ledger Evidence Reference.
  Require Original Receipt IDs to be unique within Rental Ledger.
  Require every row in Rental Ledger to be a First Light digital rental.
  Require every row in Rental Ledger to be settled.
  Require Rental Ledger to contain no refund rows.
  Require every Settlement Date in Rental Ledger to fall within Reporting Period.
```

## Technical appendix

`FirstLightRentals` uses the existing `money-rounding@1` policy. USD Rounding
Policy refers to that policy's `round` export, linked as `round_usd`.

| Input label | Key and type |
| --- | --- |
| Reporting Period | `period` as `Period` |
| Ledger Completeness | `ledger_complete` as `Bool` |
| Ledger Evidence Reference | `ledger_reference` as `Text` |
| Rental Ledger | `receipts` as a list of receipt rows |

Each receipt row includes Original Receipt ID (`original_receipt_id`,
`Id<Receipt>`), Picture and Channel (`picture`, `channel`, both `Text`),
Settled and Refund (`settled`, `refund`, both `Bool`), Settlement Date
(`settlement_date`, `Date`), and Rental Amount (`amount`, `Money<USD>`). The
First Light digital rental check requires `picture` to equal `First Light`
and `channel` to equal `digital_rental`.

The public output keys, in report order, are `recipient`, `period`,
`original_receipt_ids`, `eligible_receipts`, `exact_share`, and
`participation`. In written order the checks use
`READABLE_CALENDAR_MONTH_REQUIRED`, `RECEIPT_LEDGER_INCOMPLETE`,
`RECEIPT_LEDGER_EVIDENCE`, `RECEIPT_ID_DUPLICATE`, `RECEIPT_INELIGIBLE`,
`RECEIPT_NOT_SETTLED`, `RECEIPT_REFUND_EXCLUDED`, and `RECEIPT_OUTSIDE_PERIOD`.

## Worked review examples

Two March rentals of USD 0.10 and USD 0.12 give USD 0.22 of eligible receipts
and **USD 0.11** of participation. Two one-cent rentals give **USD 0.01**
when the share is rounded once on the total. A March 1 to May 1 batch blocks
at the calendar-month check even when every receipt falls within the supplied
dates. [Synthetic inputs](first-light.inputs.json)
