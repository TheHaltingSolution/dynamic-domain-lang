# Readable SPL 2 grammar

The opt-in marker `Readable SPL 2.` follows the participation schedule title.
The marker selects a controlled readable surface over the existing typed core.

## Sections

- The main schedule is followed by optional `Before settlement:` at column one
  and a required `Bindings:` footer. Compile the before-settlement block after
  typed input and opening declarations and before the main schedule. It allows
  `Require`, `Check each`, and local definitions derived from typed inputs or
  openings. Its definitions cannot be referenced from the main schedule, and
  its expressions cannot refer to main schedule results.
- The footer accepts `Schedule Name.`, the existing `Using` declaration,
  typed `input` and `opening` declarations, and the mappings below.
  `Input "Name" is core.path.` names an input, opening, or field projection.
  `Column "Name" as key.` names a record column for `Row's Name`.
  `Field "Name" as key.` supplies report and record field keys.
  `Closing "Name" as key.` supplies the declared opening name for a closing.
  An `Input` path starts at a declared input or opening. Mapping labels are
  unique within their namespace. The prefix `rv2_` is reserved for generated
  identifiers.
- `Incorporate policy "identifier@version".` is a top-level main statement.
  Preserve the existing policy declaration and provenance. `Policy "Name" as
  function.` is a footer mapping to a linked function for rounding.
- A main or before-settlement statement may continue on more-indented lines
  until its closing period or colon. Blocks use a colon, indent their contents
  consistently, and end at a dedent. Labels are case-sensitive and use
  identifier words separated by one space. Boolean literals and operator
  words `and`, `or`, `is`, `are`, `not`, `plus`, `less`, `times`, and `of` are
  reserved within labels. Input and calculation names share a namespace.
  Reports, columns, and closing keys are separate.

## Statements

| Form | Typed core lowering |
| --- | --- |
| `Name is expression.` or `Name are expression.` | `define` with a generated name. Use the first top-level copula. A declaration is visible to subsequent statements. |
| `Require expression or fail "CODE".` | `require expression else "CODE";` |
| `Check each Row in collection:` | Eagerly evaluate a `for each` with nested requirements and yield `true` for each row. No authored result is introduced. |
| `Name are built for each Row in collection:` | Define a list using `for each` with local definitions and requirements, ending in `Yield expression.` |
| `For settlement with Name:` | Verify that `Name` resolves to an `Id<Participant>` by emitting a fresh typed definition, then lower its indented body in a nested scope. |
| `Report Name.` or `Report Label as expression.` | Emit the resolved value to its `Field` key. |
| `Closing Label is expression.` | Set the closing state at the matching `Closing` mapping. |

Use `rv2_value_<n>` for generated definitions, `rv2_row_<n>` for explicit
loop binders, and `rv2_check_<n>` for check results. Each counter starts at
zero and advances in lowering order within its category. `For settlement`
uses the value counter for its typed check. Local definitions are limited to
their block. Reject duplicate names and shadowing of active
binders or values. Keep source origins for generated lines.

## Expressions

- Bare labels resolve to visible names. `Row's Column` resolves to the named
  field on that binder. Admit parentheses, quoted text, `true`, `false`, exact
  numeric, money and date literals using existing core literal syntax, and
  exact percentages. For example `10%` lowers to `(10.0 / 100)`.
- Use `or`, `and`, `is`, `is not`, `is at least`, `is greater than`, `is less
  than`, `is in`, `plus`, `less`, `times`, and `of`. Binary precedence, from
  low to high, is `or`, `and`, comparisons, addition/subtraction, then
  multiplication. `is in` is date membership in a period. Group any compound
  operands with parentheses when using the following phrases.
- `the lesser of left and right` lowers to `min(left, right)`.
- `value rounded to USD cents using half-even` uses `quantize`. Add
  `under Policy Name` to use a mapped rounding function. Both pass USD 0.01
  and the string `half_even`.
- `select each Row in collection where predicate` lowers to `filter`.
- `the total expression for each Row in collection` lowers to `sum`.
- `the list of expression for each Row in collection` lowers to `map`.
- `every Row in collection satisfies predicate` means that zero rows fail
  the predicate, using `sum(collection, row => if predicate then 0 else 1) == 0`.
- `Column is unique within collection` checks that each row's mapped column
  occurs exactly once within that list. Use `rv2_unique_row` for the outer
  row, `rv2_unique_other` for the inner `filter`, and `rv2_item` for counting.
  The collection expression's expansion is limited to 16,384 Unicode scalars
  because both checks refer to it. A named collection keeps that expansion small.
- `the number of items in collection` lowers to `sum(collection, rv2_item => 1)`.
- `collection joined with collection` lowers to `concat`.
- `the start of period` and `the end of period` project `.start` and `.end`.
- `period is a calendar month` uses `is_calendar_month(period)`.
- `date advanced by amount calendar months` uses
  `add_calendar_months(date, amount, "reject_invalid_day")`.
- `value has documented text` checks `get_or(value, "") != ""`.
- `record of Label, Label as expression` uses the `Field` mappings for record
  keys. A bare label also supplies its value. Commas and ` as ` delimit
  components at the top expression level.
- `convert amount from EUR to USD on date using quote` lowers to
  `convert_eur_to_usd(amount, date, quote)`. Its admission is the existing
  typed FX feature.

Calculation names resolve from their declarations. The footer takes typed
interface mappings. Both frontends lower independently to the same core.

The executable examples cover [First Light's monthly validation](examples/readable-review/first-light-v2.spl),
[Quiet Bay's advance recovery and carry](examples/readable-review/quiet-bay-v2.spl),
and [North Harbor's typed conversion](examples/readable-review/north-harbor-fx-v2.spl).
North Harbor declares `uses "spl.fx.eur-usd/1"` to enable the checked conversion.
Existing schedules can use the earlier Readable surface for forms outside this
grammar.
