# Readable SPL names and visible calculation rules

Language design proposal, 29 November 2026. The first prototype should use
North Harbor to test whether a participant can follow eligibility, conversion,
rounding, and reporting from the main schedule. The compiler should resolve
names introduced by that schedule directly. Typed input labels and public
output keys continue to identify their respective interfaces.

## Names declared in the schedule

In `Domestic Receipts are …`, the definition introduces `Domestic Receipts`.
Later references to that exact phrase resolve to the same declaration. The
compiler can generate a private core identifier such as `Domestic_Receipts`
or allocate a fresh identifier when that spelling is already used. The authored
phrase and location belong in compiler diagnostics and expansion review.
The definition is the entire declaration. A report that uses the value can
still specify how it appears in the external output.

Parse the controlled statement and expression forms first. In a definition,
the first unquoted `is` or `are` at statement level delimits the name. In an
expression, `plus`, `less`, `across`,
and other operators are recognized where the grammar expects them. Where the
grammar expects a named operand, look it up among declared names in scope.
This lets `Domestic Receipts` coexist with `Domestic Receipt Amount`. It also
gives a misspelled or unknown phrase a specific diagnostic. Reserve operator
words in the first version of unquoted names. Test an explicit delimiter for
exceptional names only if the examples show a need for one.

Use the authored name's word sequence as its identity before lowering. Define
case and spacing behavior for the new syntax, reject duplicate declarations
and conflicts with external labels in the same scope, and test generated-name
collisions with existing identifiers. Branch merges and settlement blocks
need explicit visibility rules. A misspelling or an out-of-scope name should
produce a diagnostic at the reference. Prefer an opt-in syntax version so an
existing explicit `Bind` retains its approved meaning.

## Reporting a collection

Today, `Iterate "Converted Receipts" as row in converted into converted_rows.`
registers a collection expression, a row binder, and the result name for an
explicit `For each` block. A total uses the registered collection and row
binder. `Report Converted Receipts.` resolves the value through `Bind` and the
port through `Field`. The `converted_rows` name has no role in that report.
[North Harbor review schedule](examples/readable-review/north-harbor-fx.spl)

When `Converted Receipts` is declared as a list, `Report Converted Receipts.`
can emit that value directly. A total can introduce its row binder internally
and resolve its projection against the typed row. Keep the existing public key
`eur_receipt_valuations` when replaying North Harbor through its current
consumer. The existing quoted-port form can carry that key explicitly.

```spl
Report "eur_receipt_valuations": Converted Receipts.
```

An `Iterate` equivalent is only needed when an authored rule introduces an
actual per-row computation. A plain report of a named list has all the value
information it needs in the declaration.

## Automatic checks before settlement

An explicit `Before settlement:` section lets authors put checks on the
supplied data in a reviewable section of the schedule. The frontend places
these checks after typed input admission and before the settlement calculation,
even when the section appears later on the page. For each period, evaluate the
checks in written order and stop at the first failure. Each rule may refer to
typed inputs, typed opening state, and its own row scope. A reference to a value
defined in the settlement calculation is an error. Keep the rule's authored
span and diagnostic.

North Harbor checks IDs, source references, and dates for every supplied
receipt here. Conversion checks belong inside the conversion block, where
eligibility first identifies which EUR receipts need quotes. The technical
appendix can map typed input labels, report keys, and diagnostics. The
[full North Harbor draft](examples/readable-review/north-harbor-bindings-draft.md)
shows all three parts together.

## North Harbor review prototype

```spl
Domestic Receipts are USD Receipts where Eligible is true.
Converted Receipts are the eligible EUR Receipts converted to USD using Exchange Quotes:
  Require exactly one quote on each receipt date.
  Require the quote to have an ID and evidence reference.
  Require the quote to convert EUR to USD at a positive USD-per-EUR rate.

Eligible USD Settlement Gross is the total Receipt Amount across Domestic Receipts
  plus the total USD Conversion Amount across Converted Receipts.
Exact Royalty is 10% of Eligible USD Settlement Gross.
Payable Royalty is Exact Royalty rounded to USD cents using half-even.
Report Domestic Receipts.
Report Converted Receipts.
```

The quote rule must count **all** same-day quotes before checking direction or
other evidence on the selected quote. Filtering by direction before counting
would accept one correct quote alongside a second wrong-direction quote. Keep
distinct missing-quote and ambiguous-quote diagnostics. Model selection and
validation as part of the conversion that constructs each valuation. Retain the
original receipt, source currency, applied quote, and exact USD amount in each
reported valuation. The gross line needs explicit statement continuation and
two aggregate operands in the expression grammar.

The existing executable draft evaluates its supporting definitions before the
named feed check, and its receipt checks run per row in a defined order. The
proposed before-settlement rules spell out that order. Compare cases where
several rules fail together. For example, a missing receipt source reference
should block before a missing quote. An intentional change to failure
precedence belongs in the new review.

First Light and Quiet Bay need distinct admission phrases. First Light
rejects an invalid purported eligible ledger. Quiet Bay admits matching rows
from broader inputs and checks the admitted rows. Compare wording like this
against the full [First Light](examples/readable-review/first-light-bindings-draft.md)
and [Quiet Bay](examples/readable-review/quiet-bay-bindings-draft.md) draft schedules.

```spl
Require every supplied rental to be a settled First Light digital rental, with no refund.
Require every supplied rental's settlement date to fall within the calendar month.
```

```spl
Admitted Receipt Rows are Receipt Rows for this Asset where Eligible is true.
Admitted Posted Cost Rows are Cost Rows for this Asset where Allowed and Posted are true
  and Documentation Reference is present and nonempty.
```

Quiet Bay decodes every supplied row, including rows later excluded by these
predicates. Its date and ID checks cover the admitted rows. IDs are unique
within each admitted ledger, and the receipt and cost ledgers may share an ID.
The asset is supplied by the typed settlement scope and checked against the
opening state. Keep the January 2026 anchor and month index in the period rule.

Terms that change row admission, timing, amounts, or evidence requirements
belong in the reviewed calculation or in an explicitly incorporated, pinned
policy the reader can inspect. Mechanical record construction and date or
decimal transport can stay in supporting declarations when they implement a
visible rule.

## Prototype acceptance checks

- Compare short contract passages across all three demos. Ask the language-design
  agent to check unquoted name boundaries, lexical scope, branch joins, ambiguous
  references, and readable collection and guard clauses before freezing grammar.
- Have the implementation agent build the smallest opt-in frontend slice in
  Lean and Python, using existing typed core operations where possible. Check
  source spans, name errors, and matching lowerings on both frontends. Show the
  authored declaration behind each generated reference in `spl expand`.
- Verify that `Before settlement:` checks run automatically before the
  calculation, keep their first-failure order, and reject references to
  calculation results. Check authored rule spans in the expansion map and
  compiler diagnostics.
- Check exact amounts, report keys and row contents, carry, and the deciding
  diagnostics against the reviewed schedules. Include an ineligible supplied row
  with bad provenance, a duplicate ID across currencies, a same-day wrong-direction
  quote alongside a valid one, and missing quote evidence. Compare blank-input
  and multi-failure cases where rule placement could change blocked behavior.
- Run the pinned build, both smokes, focused regressions, and the relevant
  certificate census when the prototype changes compiler code. The participant
  reviews the contract rules, typed interfaces, and linked policies. The
  certificate checks the exact authored schedule's translation.
