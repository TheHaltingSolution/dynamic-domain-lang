import SPL.Runtime

/-!
Independent coordinator supplement for candidate 0e00e0791147990a10a487edf45743b5ab07a665.
The runtime primitive receives the erased encodings of typed EUR money, a
receipt date, and six structured quote fields. Calendar interpretation assumes
valid canonical date inputs.
-/
namespace CoordinatorFx

inductive Currency where
  | eur
  | usd

structure Money (currency : Currency) where
  amount : Rat

structure Date where
  canonical : String

structure Quote where
  id : String
  evidenceRef : String
  effectiveDate : Date
  fromCurrency : String
  toCurrency : String
  usdPerEur : Rat

/-- The refinement depends on field lookup results independently of their order. -/
structure QuoteEncoding (quote : Quote) (value : SPL.Value) : Prop where
  id : SPL.field value "id" = .ok (.text quote.id)
  evidenceRef : SPL.field value "evidence_ref" = .ok (.text quote.evidenceRef)
  effectiveDate : SPL.field value "effective_date" = .ok (.text quote.effectiveDate.canonical)
  fromCurrency : SPL.field value "from_currency" = .ok (.text quote.fromCurrency)
  toCurrency : SPL.field value "to_currency" = .ok (.text quote.toCurrency)
  usdPerEur : SPL.field value "usd_per_eur" = .ok (.num quote.usdPerEur)

def Quote.toValue (quote : Quote) : SPL.Value :=
  .obj [
    ("id", .text quote.id),
    ("evidence_ref", .text quote.evidenceRef),
    ("effective_date", .text quote.effectiveDate.canonical),
    ("from_currency", .text quote.fromCurrency),
    ("to_currency", .text quote.toCurrency),
    ("usd_per_eur", .num quote.usdPerEur)]

abbrev Quote.hasEvidence (quote : Quote) : Prop :=
  quote.id ≠ "" ∧ quote.evidenceRef ≠ ""

abbrev Quote.isEurToUsd (quote : Quote) : Prop :=
  quote.fromCurrency = "EUR" ∧ quote.toCurrency = "USD"

/-- Directed USD-per-EUR quote contract, with the runtime diagnostic precedence. -/
def specification (amount : Money .eur) (receiptDate : Date) (quote : Quote) :
    Except String (Money .usd) :=
  if quote.hasEvidence then
    if quote.isEurToUsd then
      if quote.effectiveDate.canonical = receiptDate.canonical then
        if 0 < quote.usdPerEur then .ok ⟨amount.amount * quote.usdPerEur⟩
        else .error "FX_QUOTE_RATE"
      else .error "FX_QUOTE_DATE"
    else .error "FX_QUOTE_DIRECTION"
  else .error "FX_QUOTE_EVIDENCE"

def encodeResult : Except String (Money .usd) → SPL.Eval SPL.Value
  | .ok amount => .ok (.num amount.amount)
  | .error code => .error code

private theorem encodeResult_if (condition : Prop) [Decidable condition]
    (yes no : Except String (Money .usd)) :
    encodeResult (if condition then yes else no) =
      if condition then encodeResult yes else encodeResult no := by
  split <;> rfl

theorem runtime_refines_specification (amount : Money .eur) (receiptDate : Date)
    (quote : Quote) (runtimeQuote : SPL.Value) (encoded : QuoteEncoding quote runtimeQuote) :
    SPL.convertEurToUsd (.num amount.amount) (.text receiptDate.canonical) runtimeQuote =
      encodeResult (specification amount receiptDate quote) := by
  simp only [specification, encodeResult_if]
  simp [SPL.convertEurToUsd, SPL.asNum, SPL.asText, encoded.id, encoded.effectiveDate,
    encoded.fromCurrency, encoded.toCurrency, encoded.usdPerEur, encoded.evidenceRef,
    Bind.bind, Except.bind, Pure.pure, Except.pure, throw, throwThe, MonadExceptOf.throw,
    Quote.hasEvidence, Quote.isEurToUsd, encodeResult]

theorem quote_toValue_encoding (quote : Quote) : QuoteEncoding quote quote.toValue := by
  constructor <;> rfl

theorem runtime_refines_canonical_quote (amount : Money .eur) (receiptDate : Date)
    (quote : Quote) :
    SPL.convertEurToUsd (.num amount.amount) (.text receiptDate.canonical) quote.toValue =
      encodeResult (specification amount receiptDate quote) :=
  runtime_refines_specification amount receiptDate quote quote.toValue
    (quote_toValue_encoding quote)

theorem exact_directed_product (amount : Money .eur) (receiptDate : Date) (quote : Quote)
    (evidence : quote.hasEvidence) (direction : quote.isEurToUsd)
    (dateMatches : quote.effectiveDate.canonical = receiptDate.canonical)
    (positive : 0 < quote.usdPerEur) :
    SPL.convertEurToUsd (.num amount.amount) (.text receiptDate.canonical) quote.toValue =
      .ok (.num (amount.amount * quote.usdPerEur)) := by
  rw [runtime_refines_canonical_quote]
  simp only [specification, ite_eq_left evidence, ite_eq_left direction,
    ite_eq_left dateMatches, ite_eq_left positive, encodeResult]

theorem refuses_empty_evidence (amount : Money .eur) (receiptDate : Date) (quote : Quote)
    (missingEvidence : ¬ quote.hasEvidence) :
    SPL.convertEurToUsd (.num amount.amount) (.text receiptDate.canonical) quote.toValue =
      .error "FX_QUOTE_EVIDENCE" := by
  rw [runtime_refines_canonical_quote]
  simp [specification, encodeResult, missingEvidence]

theorem refuses_other_direction (amount : Money .eur) (receiptDate : Date) (quote : Quote)
    (evidence : quote.hasEvidence) (directionMismatch : ¬ quote.isEurToUsd) :
    SPL.convertEurToUsd (.num amount.amount) (.text receiptDate.canonical) quote.toValue =
      .error "FX_QUOTE_DIRECTION" := by
  rw [runtime_refines_canonical_quote]
  simp only [specification, ite_eq_left evidence, ite_eq_right directionMismatch, encodeResult]

theorem refuses_date_mismatch (amount : Money .eur) (receiptDate : Date) (quote : Quote)
    (evidence : quote.hasEvidence) (direction : quote.isEurToUsd)
    (dateMismatch : quote.effectiveDate.canonical ≠ receiptDate.canonical) :
    SPL.convertEurToUsd (.num amount.amount) (.text receiptDate.canonical) quote.toValue =
      .error "FX_QUOTE_DATE" := by
  rw [runtime_refines_canonical_quote]
  simp only [specification, ite_eq_left evidence, ite_eq_left direction, ite_eq_right dateMismatch, encodeResult]

theorem refuses_nonpositive_rate (amount : Money .eur) (receiptDate : Date) (quote : Quote)
    (evidence : quote.hasEvidence) (direction : quote.isEurToUsd)
    (dateMatches : quote.effectiveDate.canonical = receiptDate.canonical)
    (nonpositive : ¬ (0 < quote.usdPerEur)) :
    SPL.convertEurToUsd (.num amount.amount) (.text receiptDate.canonical) quote.toValue =
      .error "FX_QUOTE_RATE" := by
  rw [runtime_refines_canonical_quote]
  simp only [specification, ite_eq_left evidence, ite_eq_left direction,
    ite_eq_left dateMatches, ite_eq_right nonpositive, encodeResult]

/-- The raw primitive compares date strings. The caller supplies valid dates. -/
theorem accepts_matching_non_date_text :
    SPL.convertEurToUsd (.num 1) (.text "not-a-date")
      (Quote.toValue ⟨"quote-1", "source-1", ⟨"not-a-date"⟩, "EUR", "USD", 1⟩) =
      .ok (.num 1) := by
  rw [runtime_refines_canonical_quote]
  have positive : (0 : Rat) < 1 := by decide
  simp [specification, Quote.hasEvidence, Quote.isEurToUsd, encodeResult, positive]

#print axioms runtime_refines_specification
#print axioms runtime_refines_canonical_quote
#print axioms exact_directed_product
#print axioms refuses_empty_evidence
#print axioms refuses_other_direction
#print axioms refuses_date_mismatch
#print axioms refuses_nonpositive_rate
#print axioms accepts_matching_non_date_text

end CoordinatorFx
