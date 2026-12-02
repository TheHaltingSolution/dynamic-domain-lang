import SPL.Parser

/-! The opt-in Readable SPL frontend lowers authored rules to typed-core source.
Every generated line retains the span of the rule that introduced it. -/
namespace SPL.ReadableV2
open SPL.Syntax

structure Line where
  text : String
  indent : Nat
  span : Span
  deriving Inhabited

structure Expansion where
  source : String
  origins : Array Span
  metadataSpan : Span

private def strip (text : String) : String := text.trimAscii.toString

private def drop (text : String) (length : Nat) : String :=
  String.ofList (text.toList.drop length)

private def take (text : String) (length : Nat) : String :=
  String.ofList (text.toList.take length)

private def fail (line : Line) (message : String)
    (code : String := "READABLE_SYNTAX_ERROR") : Except Diagnostic α :=
  throw { code, message, span := line.span }

private def letter (c : Char) : Bool :=
  ('a' ≤ c && c ≤ 'z') || ('A' ≤ c && c ≤ 'Z') || c == '_'

private def digit (c : Char) : Bool := '0' ≤ c && c ≤ '9'

private def identifier (text : String) : Bool :=
  match text.toList with
  | first :: rest => letter first && rest.all (fun c => letter c || digit c)
  | [] => false

private def quoted (text : String) : String := (Lean.Json.str text).compress

-- Match syntax only outside strings and nested expressions.
private def splitTop (text separator : String) : Option (String × String) := Id.run do
  let chars := text.toList
  let needle := separator.toList
  let mut tail := chars
  let mut offset := 0
  let mut depth := 0
  let mut inString := false
  let mut escaped := false
  for c in chars do
    if !inString && depth == 0 && tail.take needle.length == needle then
      return some (String.ofList (chars.take offset), String.ofList (tail.drop needle.length))
    if inString then
      inString := escaped || c != '"'
      escaped := !escaped && c == '\\'
    else if c == '"' then inString := true
    else if ['(', '[', '{'].contains c then depth := depth + 1
    else if [')', ']', '}'].contains c then depth := depth - 1
    tail := tail.drop 1
    offset := offset + 1
  return none

private def splitFields (text separator : String) : List String := Id.run do
  let mut pieces := []
  let mut remaining := text
  while let some (first, rest) := splitTop remaining separator do
    pieces := strip first :: pieces
    remaining := rest
  return (strip remaining :: pieces).reverse

private def nameWords (text : String) : Bool :=
  (text.splitOn " ").all fun word => identifier word &&
    !["and", "or", "is", "are", "not", "plus", "less", "times", "of", "true", "false"].contains word

private def checkName (line : Line) (text : String) : Except Diagnostic Unit := do
  unless nameWords text do fail line s!"Invalid Readable name: {text}"
  if text.startsWith "rv2_" then fail line s!"Reserved identifier: {text}" "READABLE_RESERVED_NAME"

private def checkKey (line : Line) (key : String) : Except Diagnostic Unit := do
  unless identifier key do fail line s!"Expected a core identifier: {key}"
  if key.startsWith "rv2_" then fail line s!"Reserved identifier: {key}" "READABLE_RESERVED_NAME"

private def literalString (line : Line) (text : String) : Except Diagnostic String := do
  let tokens ← (SPL.Parser.lex text).mapError fun diagnostic => { diagnostic with span := line.span }
  let token := tokens[0]!
  unless tokens.size == 2 && token.kind == "string" && token.span.start == 0 &&
      token.span.stop == text.length do fail line "Expected a quoted string"
  return token.value

private def checkMetadata (line : Line) (text : String) : Except Diagnostic Unit := do
  let invalid := fail line "Expected the typed core Using declaration"
  let tokens ← (SPL.Parser.lex text).mapError fun diagnostic => { diagnostic with span := line.span }
  let count := tokens.size - 1
  unless count ≥ 6 && count % 2 == 0 do invalid
  let mut start := 0
  for i in [:count] do
    let token := tokens[i]!
    unless token.span.start == start do invalid
    if i % 2 == 0 then
      let keyword := #["language", "core", "schema"][i / 2]?.getD "uses"
      unless token.kind == "identifier" && token.value == keyword do invalid
    else
      unless token.kind == "string" do invalid
    start := token.span.stop + 1
  unless start == text.length + 1 do invalid

private def mapping (line : Line) (head verb : String) : Except Diagnostic (String × String) := do
  let body := take (drop line.text head.length) (line.text.length - head.length - 1)
  let some (label, key) := splitTop body verb | fail line "Expected a quoted label and its mapping"
  let label ← literalString line label
  checkName line label
  return (label, key)

private abbrev Names := List (String × String)

private structure Config where
  schedule : Option String := none
  metadata : Option (String × Span) := none
  declarations : Array (String × Span) := #[]
  inputs : Names := []
  columns : Names := []
  fields : Names := []
  closings : Names := []
  policies : Names := []

private def insertMapping (line : Line) (names : Names) (label key : String) : Except Diagnostic Names := do
  if (names.lookup label).isSome then
    fail line s!"Duplicate name: {label}" "READABLE_DUPLICATE_NAME"
  return (label, key) :: names

private def parseFooter (heading : Line) (lines : Array Line) : Except Diagnostic Config := do
  let mut config : Config := {}
  let mut ports : List String := []
  let mut openings : List String := []
  let mut paths : Array (Line × String) := #[]
  let level := lines[0]?.map (·.indent) |>.getD 0
  for line in lines do
    unless level > 0 && line.indent == level do
      fail line "Bindings entries must share indentation" "READABLE_INDENTATION"
    let text := line.text
    if text.endsWith ";" && (text.startsWith "input " || text.startsWith "opening ") then
      let parsed ← (SPL.Parser.parse ("schedule Footer language \"spl/0.1-draft\" core \"spl-core/0.1-draft\" schema \"spl-data/0.1-draft\" { " ++ text ++ " }")).mapError
        fun diagnostic => { diagnostic with span := line.span }
      let (key, isOpening) ← match parsed.declarations with
        | [.input _ key _] => pure (key, false)
        | [.opening _ key _ _] => pure (key, true)
        | _ => fail line "Each typed Bindings entry must declare one input or opening"
      checkKey line key
      if ports.contains key then fail line s!"Duplicate name: {key}" "READABLE_DUPLICATE_NAME"
      ports := key :: ports
      if isOpening then openings := key :: openings
      config := { config with declarations := config.declarations.push (text, line.span) }
    else
      unless text.endsWith "." do fail line "Bindings entries must end with a period"
      if text.startsWith "Schedule " then
        if config.schedule.isSome then fail line "Duplicate Schedule declaration"
        let name := take (drop text 9) (text.length - 10)
        checkKey line name
        config := { config with schedule := some name }
      else if text.startsWith "Using " then
        if config.metadata.isSome then fail line "Duplicate Using declaration"
        let metadata := take (drop text 6) (text.length - 7)
        checkMetadata line metadata
        config := { config with metadata := some (metadata, line.span) }
      else if text.startsWith "Input " then
        let (label, key) ← mapping line "Input " " is "
        let parts := key.splitOn "."
        for part in parts do checkKey line part
        paths := paths.push (line, parts.head!)
        config := { config with inputs := ← insertMapping line config.inputs label key }
      else if text.startsWith "Column " then
        let (label, key) ← mapping line "Column " " as "
        checkKey line key
        config := { config with columns := ← insertMapping line config.columns label key }
      else if text.startsWith "Field " then
        let (label, key) ← mapping line "Field " " as "
        checkKey line key
        config := { config with fields := ← insertMapping line config.fields label key }
      else if text.startsWith "Closing " then
        let (label, key) ← mapping line "Closing " " as "
        checkKey line key
        paths := paths.push (line, key)
        config := { config with closings := ← insertMapping line config.closings label key }
      else if text.startsWith "Policy " then
        let (label, key) ← mapping line "Policy " " as "
        checkKey line key
        config := { config with policies := ← insertMapping line config.policies label key }
      else
        fail line "Unsupported Bindings entry"
  for (line, key) in paths do
    let known := if line.text.startsWith "Closing " then openings else ports
    unless known.contains key do fail line s!"Unknown input or opening: {key}" "READABLE_UNKNOWN_NAME"
  unless config.schedule.isSome && config.metadata.isSome do
    fail heading "Bindings must explicitly declare Schedule and Using versions"
  return config

private structure Scope where
  values : Names := []
  rows : Names := []

private def Scope.checkNew (scope : Scope) (line : Line) (name : String) : Except Diagnostic Unit := do
  checkName line name
  if (scope.values.lookup name).isSome || (scope.rows.lookup name).isSome then
    fail line s!"Duplicate or shadowed name: {name}" "READABLE_DUPLICATE_NAME"

private structure State where
  output : Array (String × Span) := #[]
  nextValue : Nat := 0
  nextRow : Nat := 0
  nextCheck : Nat := 0
  policies : List String := []

private abbrev Lower := StateT State (Except Diagnostic)

private def lift (result : Except Diagnostic α) : Lower α :=
  match result with
  | .ok value => pure value
  | .error diagnostic => throw diagnostic

private def abort (line : Line) (message : String)
    (code : String := "READABLE_SYNTAX_ERROR") : Lower α :=
  lift (fail line message code)

private def emit (line : Line) (text : String) : Lower Unit :=
  modify fun state => { state with output := state.output.push (text, line.span) }

private def freshValue : Lower String := do
  let state ← get
  set { state with nextValue := state.nextValue + 1 }
  return s!"rv2_value_{state.nextValue}"

private def freshRow : Lower String := do
  let state ← get
  set { state with nextRow := state.nextRow + 1 }
  return s!"rv2_row_{state.nextRow}"

private def freshCheck : Lower String := do
  let state ← get
  set { state with nextCheck := state.nextCheck + 1 }
  return s!"rv2_check_{state.nextCheck}"

private def lookup (line : Line) (names : Names) (phrase : String) : Lower String :=
  match names.lookup phrase with
  | some value => pure value
  | none => abort line s!"Unknown name: {phrase}" "READABLE_UNKNOWN_NAME"

private def val (line : Line) (scope : Scope) (phrase : String) : Lower String :=
  lookup line (scope.rows ++ scope.values) phrase

private def splitFirst (text : String) (separators : List (String × String)) :
    Option (String × String × String) :=
  separators.foldl (fun best (separator, op) =>
    match splitTop text separator with
    | none => best
    | some (left, right) =>
      if best.any (fun candidate => candidate.1.length ≤ left.length) then best
      else some (left, op, right)) none

private def endBefore (text suffix : String) : Option String :=
  if text.endsWith suffix then some (take text (text.length - suffix.length)) else none

private def moneyCode (word : String) : Bool :=
  word.length == 3 && word.toList.all (fun c => 'A' ≤ c && c ≤ 'Z')

private def simpleLiteral (line : Line) (value : String) : Lower (Option String) := do
  if value == "true" || value == "false" then return some value
  if value.startsWith "\"" then
    let _ ← lift (literalString line value)
    return some value
  if !((value.toList.head?).any digit || value.startsWith "-" ||
      value.startsWith "date " || moneyCode (value.splitOn " ").head!) then
    return none
  let percent := value.endsWith "%"
  let candidate := if percent then take value (value.length - 1) else value
  let tokens ← lift ((SPL.Parser.lex candidate).mapError fun diagnostic =>
    { diagnostic with span := line.span })
  let items := tokens.toList.dropLast
  match items with
  | [number] =>
    if number.kind == "number" then
      if percent then
        unless number.span.stop == candidate.length do return none
        return some (s!"({candidate}{if candidate.contains '.' then "" else ".0"} / 100)")
      return some value
  | [first, second] =>
    if !percent && ((first.value == "-" && second.kind == "number") ||
      (moneyCode first.value && second.kind == "number") ||
      (first.value == "date" && second.kind == "string")) then
      return some value
  | [first, second, third] =>
    if !percent && ((first.value == "-" && moneyCode second.value && third.kind == "number") ||
        (moneyCode first.value && second.value == "-" && third.kind == "number")) then
      return some value
  | _ => pure ()
  return none

private def bindRow (scope : Scope) (line : Line) (name : String) : Lower (String × Scope) := do
  lift (scope.checkNew line name)
  let row ← freshRow
  return (row, { scope with rows := (name, row) :: scope.rows })

private def binaryGroups : List (List (String × String)) :=
  [[(" or ", "or")], [(" and ", "and")],
   [(" is at least ", ">="), (" is greater than ", ">"), (" is less than ", "<"),
    (" is not ", "!="), (" is in ", "in_period"), (" is ", "==")],
   [(" joined with ", "concat")], [(" plus ", "+"), (" less ", "-")],
   [(" times ", "*"), (" of ", "*")]]

private partial def expr (config : Config) (scope : Scope) (line : Line)
    (raw : String) (depth : Nat := 0) : Lower String := do
  if depth > 96 then abort line "Readable expression nesting exceeds 96" "RESOURCE_LIMIT"
  let text := strip raw
  let lower := fun value => expr config scope line value (depth + 1)
  if text.startsWith "(" then
    if let some (body, "") := splitTop (drop text 1) ")" then return ← lower body
  if text.startsWith "record of " then
    let mut fields := []
    let mut keys : List String := []
    for part in splitFields (drop text 10) "," do
      let (label, rhs) := (splitTop part " as ").getD (part, part)
      let key ← lookup line config.fields label
      if keys.contains key then abort line s!"Duplicate record key: {key}" "READABLE_DUPLICATE_NAME"
      keys := key :: keys
      fields := s!"{key}: {← lower rhs}" :: fields
    return "{ " ++ String.intercalate ", " fields.reverse ++ " }"
  if text.startsWith "the lesser of " then
    let some (left, right) := splitTop (drop text 14) " and " | abort line "Lesser amount requires two operands"
    return s!"min({← lower left}, {← lower right})"
  if text.startsWith "the start of " || text.startsWith "the end of " then
    let start := text.startsWith "the start of "
    let field := if start then "start" else "end"
    return s!"({← lower (drop text (if start then 13 else 11))}).{field}"
  if text.startsWith "the number of items in " then
    return s!"sum({← lower (drop text 23)}, rv2_item => 1)"
  if text.startsWith "select each " || text.startsWith "every " then
    let selection := text.startsWith "select each "
    let body := drop text (if selection then 12 else 6)
    let some (name, tail) := splitTop body " in " | abort line "Expected a row and collection"
    let some (source, predicate) := splitTop tail (if selection then " where " else " satisfies ")
      | abort line "Expected a row predicate"
    let source ← lower source
    let (row, localScope) ← bindRow scope line name
    let condition ← expr config localScope line predicate (depth + 1)
    if selection then return s!"filter({source}, {row} => {condition})"
    return s!"(sum({source}, {row} => if {condition} then 0 else 1) == 0)"
  if text.startsWith "the total " || text.startsWith "the list of " then
    let total := text.startsWith "the total "
    let body := drop text (if total then 10 else 12)
    let some (projection, tail) := splitTop body " for each " | abort line "Expected a projection and row"
    let some (name, collection) := splitTop tail " in " | abort line "Expected a row and collection"
    let source ← lower collection
    let (row, localScope) ← bindRow scope line name
    let body ← expr config localScope line projection (depth + 1)
    let fn := if total then "sum" else "map"
    return s!"{fn}({source}, {row} => {body})"
  if text.startsWith "convert " then
    let some (amount, tail) := splitTop (drop text 8) " from EUR to USD on "
      | abort line "Expected a directed EUR to USD conversion"
    let some (date, quote) := splitTop tail " using " | abort line "Expected a conversion date and quote"
    return s!"convert_eur_to_usd({← lower amount}, {← lower date}, {← lower quote})"
  if let some (amount, rule) := splitTop text " rounded to USD cents using " then
    let fn ← if rule == "half-even" then pure "quantize" else
      if rule.startsWith "half-even under " then lookup line config.policies (drop rule 16)
      else abort line "Expected half-even rounding, with an optional mapped policy"
    return s!"{fn}({← lower amount}, USD 0.01, \"half_even\")"
  if let some period := endBefore text " is a calendar month" then
    return s!"is_calendar_month({← lower period})"
  if let some value := endBefore text " has documented text" then
    return s!"(get_or({← lower value}, \"\") != \"\")"
  if let some body := endBefore text " calendar months" then
    let some (date, amount) := splitTop body " advanced by " | abort line "Expected date and month offset"
    return s!"add_calendar_months({← lower date}, {← lower amount}, \"reject_invalid_day\")"
  if let some (label, collection) := splitTop text " is unique within " then
    let key ← lookup line config.columns label
    let source ← lower collection
    if source.length > 16384 then
      abort line "Unique collection expansion exceeds 16384 Unicode scalars" "RESOURCE_LIMIT"
    return s!"(sum({source}, rv2_unique_row => if sum(filter({source}, rv2_unique_other => rv2_unique_other.{key} == rv2_unique_row.{key}), rv2_item => 1) == 1 then 0 else 1) == 0)"
  for separators in binaryGroups do
    if let some (left, first, right) := splitFirst text separators then
      let mut result ← lower left
      let mut rest := right
      let mut op := first
      while true do
        let next := splitFirst rest separators
        let rhs ← lower (next.map (·.1) |>.getD rest)
        result := if op == "in_period" || op == "concat" then
          s!"{op}({result}, {rhs})" else s!"({result} {op} {rhs})"
        let some (_, following, tail) := next | return result
        op := following
        rest := tail
  if let some value := (scope.rows ++ scope.values).lookup text then return value
  if let some (row, column) := splitTop text "'s " then
    return s!"{← lookup line scope.rows row}.{← lookup line config.columns column}"
  if let some literal ← simpleLiteral line text then return literal
  if text.isEmpty then abort line "Expected an expression"
  val line scope text

private def endDot (line : Line) : Lower String := do
  unless line.text.endsWith "." do abort line "Readable statements must end with a period"
  return take line.text (line.text.length - 1)

private def copulas : List (String × String) := [(" is ", "is"), (" are ", "are")]

private def policyIdentity (value : String) : Bool :=
  let alnum := fun c => (letter c && c != '_') || digit c
  match value.splitOn "@" with
  | [name, version] =>
    [name, version].all (fun word => (word.toList.head?).any alnum) &&
    name.toList.all (fun c => alnum c || "._/-".contains c) &&
    version.toList.all (fun c => alnum c || "._-".contains c)
  | _ => false

private inductive Block where
  | main | before | settlement | check | build
  deriving BEq

private def Block.name : Block → String
  | .main => "main schedule"
  | .before => "Before settlement"
  | .settlement => "settlement"
  | .check => "Check each"
  | .build => "build"

private def Block.canDefine (mode : Block) : Bool := mode != .check

private def Block.canPublish (mode : Block) : Bool := mode == .main || mode == .settlement

private def childIndent (lines : Array Line) (index : Nat) (parent : Line) : Lower Nat := do
  let some first := lines[index]? | abort parent "Block must contain statements"
  unless first.indent > parent.indent do abort parent "Block must contain indented statements" "READABLE_INDENTATION"
  return first.indent

private def checkPolicy (line : Line) : Lower Unit := do
  let raw := drop (← endDot line) 19
  let policy ← lift (literalString line raw)
  unless policyIdentity policy do abort line "Policy identity must be an explicit identifier@version"
  let state ← get
  if state.policies.contains policy then abort line "Duplicate incorporated policy"
  emit line s!"define incorporated_policy_{state.policies.length} : Text = {quoted policy};"
  modify fun state => { state with policies := policy :: state.policies }

private partial def compileBlock (config : Config) (lines : Array Line) (start level : Nat)
    (initialScope : Scope) (mode : Block) (depth : Nat := 0) : Lower Nat := do
  let mut scope := initialScope
  let mut index := start
  let mut sawYield := false
  if depth > 64 then
    abort (lines[start]?.getD default) "Readable block nesting exceeds 64" "RESOURCE_LIMIT"
  while index < lines.size && lines[index]!.indent ≥ level do
    let line := lines[index]!
    unless line.indent == level do abort line "Statements in a block must share indentation" "READABLE_INDENTATION"
    if sawYield then abort line "Yield must be the last statement in its build"
    let text := line.text
    let lower := expr config scope line
    if text.startsWith "Incorporate policy " then
      unless mode == .main do abort line "Incorporate policy is a top-level statement"
      checkPolicy line
    else if text.startsWith "Require " then
      let some (condition, code) := splitTop (drop (← endDot line) 8) " or fail "
        | abort line "Require needs an expression and or fail quoted-diagnostic"
      let _ ← lift (literalString line code)
      emit line s!"require {← lower condition} else {code};"
    else if text.startsWith "Report " then
      unless mode.canPublish do abort line s!"Report is outside the settlement calculation in {mode.name}"
      let body := drop (← endDot line) 7
      let (label, value) := (splitTop body " as ").getD (body, body)
      let field ← lookup line config.fields label
      emit line s!"emit {quoted field} = {← lower value};"
    else if text.startsWith "Closing " then
      unless mode.canPublish do abort line s!"Closing is outside the settlement calculation in {mode.name}"
      let some (label, value) := splitTop (drop (← endDot line) 8) " is "
        | abort line "Closing needs a named opening and value"
      let key ← lookup line config.closings label
      emit line s!"closing {key} = {← lower value};"
    else if text.startsWith "Yield " then
      unless mode == .build do abort line "Yield requires a build block"
      emit line s!"yield {← lower (drop (← endDot line) 6)};"
      sawYield := true
    else if text.startsWith "For settlement with " && text.endsWith ":" then
      unless mode == .main do abort line "For settlement must appear in the main schedule"
      let name ← freshValue
      let label := take (drop text 20) (text.length - 21)
      emit line s!"define {name} : Id<Participant> = {← val line scope label};"
      let nestedLevel ← childIndent lines (index + 1) line
      index ← compileBlock config lines (index + 1) nestedLevel scope .settlement (depth + 1)
      continue
    else if text.startsWith "Check each " && text.endsWith ":" then
      unless mode != .build do abort line "Check each requires a declaration scope"
      let body := take (drop text 11) (text.length - 12)
      let some (binder, collection) := splitTop body " in " | abort line "Expected a row and collection"
      let name ← freshCheck
      let source ← lower collection
      let (row, localScope) ← bindRow scope line binder
      emit line (s!"define {name} = for each {row} in {source} " ++ "{")
      let nestedLevel ← childIndent lines (index + 1) line
      index ← compileBlock config lines (index + 1) nestedLevel localScope .check (depth + 1)
      emit line "yield true;"
      emit line "};"
      continue
    else if text.endsWith ":" then
      unless mode.canDefine do abort line "Check each contains only requirements"
      let body := take text (text.length - 1)
      let some (label, tail) := splitTop body " are built for each "
        | abort line "Expected a named build block"
      lift (scope.checkNew line label)
      let some (binder, collection) := splitTop tail " in " | abort line "Expected a row and collection"
      let name ← freshValue
      let source ← lower collection
      let (row, localScope) ← bindRow scope line binder
      emit line (s!"define {name} = for each {row} in {source} " ++ "{")
      let nestedLevel ← childIndent lines (index + 1) line
      index ← compileBlock config lines (index + 1) nestedLevel localScope .build (depth + 1)
      emit line "};"
      scope := { scope with values := (label, name) :: scope.values }
      continue
    else
      unless mode.canDefine do abort line "Check each contains only requirements"
      let some (label, _, value) := splitFirst (← endDot line) copulas
        | abort line "Expected name is/are expression"
      lift (scope.checkNew line label)
      let name ← freshValue
      emit line s!"define {name} = {← lower value};"
      scope := { scope with values := (label, name) :: scope.values }
    index := index + 1
  if mode == .build && !sawYield then
    abort (lines[start - 1]?.getD default) "Build block must end with Yield"
  return index

private def logicalLines (lines : Array Line) : Array Line := Id.run do
  let mut output : Array Line := #[]
  for line in lines do
    if let some head := output.back? then
      if !head.text.endsWith "." && !head.text.endsWith ":" && line.indent > head.indent then
        output := output.set! (output.size - 1)
          { head with text := head.text ++ " " ++ line.text, span := { head.span with stop := line.span.stop } }
        continue
    output := output.push line
  return output

def expand (lines : Array Line) : Except Diagnostic Expansion := do
  let title := lines[0]?.getD default
  let marker := lines[1]?.getD default
  for line in [title, marker] do
    unless line.indent == 0 do
      fail line "Title and syntax marker must start in column one" "READABLE_INDENTATION"
  let footers := (List.range lines.size).filter fun i => lines[i]!.text == "Bindings:"
  unless footers.length == 1 do fail title "Exactly one Bindings footer is required"
  let footer := footers.head!
  let heading := lines[footer]!
  unless heading.indent == 0 do fail heading "Bindings must start in column one" "READABLE_INDENTATION"
  let before := (List.range lines.size).filter fun i => lines[i]!.text == "Before settlement:"
  unless before.length ≤ 1 && before.all (· < footer) do
    fail title "At most one Before settlement block may precede Bindings"
  let config ← parseFooter heading (lines.extract (footer + 1) lines.size)
  let (metadata, metadataSpan) := config.metadata.getD default
  let schedule := config.schedule.getD ""
  let initial := #[(s!"schedule {schedule} {metadata} " ++ "{", title.span)] ++ config.declarations
  let scope : Scope := { values := config.inputs }
  let main := logicalLines (lines.extract 2 (before.head?.getD footer))
  if main.isEmpty then fail title "At least one main schedule statement is required"
  let (_, state) ← (do
    for start in before do
      let parent := lines[start]!
      unless parent.indent == 0 do abort parent "Before settlement must start in column one" "READABLE_INDENTATION"
      let pending := logicalLines (lines.extract (start + 1) footer)
      let level ← childIndent pending 0 parent
      let endIndex ← compileBlock config pending 0 level scope .before
      unless endIndex == pending.size do
        abort pending[endIndex]! "Unexpected dedent in Before settlement" "READABLE_INDENTATION"
    let _ ← compileBlock config main 0 0 scope .main
    : Lower Unit).run { output := initial }
  let output := state.output.push ("}", (lines.back?.getD default).span)
  let source := String.intercalate "\n" (output.toList.map (·.1))
  return { source, origins := output.map (·.2), metadataSpan }

end SPL.ReadableV2
