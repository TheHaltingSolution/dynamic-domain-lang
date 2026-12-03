# Checked EUR receipts for USD settlement

The opt-in feature `spl.fx.eur-usd/1` admits declarations of `Money<EUR>` in the owning source. In Readable SPL, put `uses "spl.fx.eur-usd/1"` at the end of the `Using` declaration. The base profile continues to admit `Money<USD>`. Input transport uses the existing exact-number money object, with the currency tag checked against the declared currency.

```spl
convert_eur_to_usd(original_amount, receipt_date, quote)
```

The argument types are `Money<EUR>`, `Date`, and a record containing `id: Text`, `evidence_ref: Text`, `effective_date: Date`, `from_currency: Text`, `to_currency: Text`, and `usd_per_eur: Ratio`. The result type is `Money<USD>`. The primitive requires nonempty quote identity and evidence, literal direction values EUR to USD, a quote date equal to the supplied receipt date, and a strictly positive exact factor. It returns the amount multiplied by the factor with exact rational arithmetic. Its diagnostic codes are `FX_QUOTE_EVIDENCE`, `FX_QUOTE_DIRECTION`, `FX_QUOTE_DATE`, and `FX_QUOTE_RATE`.

The checked type system rejects mixed-currency arithmetic and requires a USD quantum for a USD result. EUR input amounts support same-currency addition and comparison, and scaling by an exact ratio preserves EUR. Division of two EUR amounts is outside the profile. USD monetary literals and USD rates retain their base behavior. Core runtime values use the existing exact rational representation for both monetary types. The static checker and typed input boundary establish the currency assumptions for the runtime primitive.

The [North Harbor example](north-harbor.spl) selects exactly one quote for each included EUR receipt date. A missing or wrong-date quote produces `NH_FX_QUOTE_UNAVAILABLE` and multiple same-date quotes produce `NH_FX_QUOTE_AMBIGUOUS`. Inputs may include dates for other receipts. The schedule reports the selected original quote and receipt, converts before aggregating into USD, and quantizes the 10% royalty once using half-even cents.

The comparative certificate applies to the exact compiled schedule under checked bindings. It checks equivalence with the independently translated source and the executable entry point. Both emitted translations share the exact Lean runtime. Independent original-fact examples check the financial result, and negative cases check type and quote admission. The [runtime proof](../../Tests/SPLFxSemantics.lean) covers the primitive given typed encodings and specified quote lookups. The verified North Harbor workflow covers single-period USD settlement. EUR state migration is outside this profile. [Historical experiment evidence](../../docs/spl/fx-experiment-evidence.md)
