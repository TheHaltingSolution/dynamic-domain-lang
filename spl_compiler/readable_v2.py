"""Lower the opt-in Readable SPL surface to the existing closed core grammar."""
from __future__ import annotations

from dataclasses import dataclass, field
import json
import re

from .parser import ParseError, lex, parse
from .readable import Expansion, Line, _error, _split_phrase


_IDENTIFIER = r"[A-Za-z_][A-Za-z_0-9]*"
_LABEL = re.compile(rf"{_IDENTIFIER}(?: {_IDENTIFIER})*")
_PATH = re.compile(rf"{_IDENTIFIER}(?:\.{_IDENTIFIER})*")
_RESERVED_WORDS = frozenset("and or is are not plus less times of true false".split())
_NUMBER = r"[0-9]+(?:\.[0-9]+)?"
_STRING = r'"(?:[^"\\]|\\.)*"'
_MAPPINGS = {
    "Input": (" is ", _PATH),
    "Column": (" as ", re.compile(_IDENTIFIER)),
    "Field": (" as ", re.compile(_IDENTIFIER)),
    "Closing": (" as ", re.compile(_IDENTIFIER)),
    "Policy": (" as ", re.compile(_IDENTIFIER)),
}
_BINARY = (
    ((" or ", "or"),),
    ((" and ", "and"),),
    ((" is greater than ", ">"), (" is less than ", "<"), (" is at least ", ">="),
     (" is not ", "!="), (" is in ", "in_period"), (" is ", "==")),
    ((" joined with ", "concat"),),
    ((" plus ", "+"), (" less ", "-")),
    ((" times ", "*"), (" of ", "*")),
)


def _quote(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def _lex_at(text: str, line: Line):
    try:
        return lex(text, line.span["source"])
    except ParseError as error:
        raise ParseError(error.code, error.message, line.span) from None


def _literal(text: str, line: Line) -> str:
    tokens = _lex_at(text, line)
    if (len(tokens) != 2 or tokens[0].kind != "string"
            or tokens[0].span["start"] != 0 or tokens[0].span["end"] != len(text)):
        _error(line, "Expected a quoted string")
    return tokens[0].value


def _name(label: str, line: Line):
    words = label.split(" ")
    if not _LABEL.fullmatch(label) or _RESERVED_WORDS.intersection(words):
        _error(line, "Readable name must contain identifier words separated by one space")
    _reserve(words[:1], line)


def _reserve(identifiers, line: Line):
    if any(value.startswith("rv2_") for value in identifiers):
        _error(line, "The rv2_ prefix is reserved for generated names", "READABLE_RESERVED_NAME")


def _find(names, label: str, line: Line) -> str:
    if label not in names:
        _error(line, f"Unknown Readable name: {label}", "READABLE_UNKNOWN_NAME")
    return names[label]


def _fresh_name(label: str, active, line: Line):
    _name(label, line)
    if label in active:
        _error(line, f"Duplicate or shadowed Readable name: {label}", "READABLE_DUPLICATE_NAME")


def _first_split(text: str, options):
    first = None
    for separator, value in options:
        match = _split_phrase(text, separator)
        if match and (first is None or len(match[0]) < len(first[0])):
            first = match[0], value, match[1]
    return first


def _last_split(text: str, options):
    """Find the last same-precedence operator, making infix forms left-associative."""
    tail = text
    last = None
    while split := _first_split(tail, options):
        left, value, remainder = split
        offset = len(text) - len(tail) + len(left)
        last = offset, value
        tail = remainder
    if last:
        offset, value = last
        return text[:offset], value, tail
    return None


def _parts(text: str, separator: str, line: Line):
    split = _split_phrase(text, separator)
    if not split or not all(part.strip() for part in split):
        _error(line, f"Expected {separator.strip()} and its operands")
    return split


def _group(text: str) -> bool:
    if not text.startswith("(") or not text.endswith(")"):
        return False
    depth = 0
    quoted = escaped = False
    for index, char in enumerate(text):
        if quoted:
            quoted, escaped = escaped or char != '"', not escaped and char == "\\"
        elif char == '"':
            quoted = True
        elif char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
            if not depth:
                return index == len(text) - 1
    return False


@dataclass
class _Config:
    schedule: str
    metadata: str
    declarations: list[tuple[str, dict]]
    mappings: dict[str, dict[str, str]]
    input_spans: dict[str, dict]


def _footer(heading: Line, lines: list[Line]) -> _Config:
    schedule = metadata = None
    declarations = []
    mappings = {kind: {} for kind in _MAPPINGS}
    input_spans = {}
    typed_names, openings = set(), set()
    paths = []
    level = lines[0].indent if lines else 0
    for line in lines:
        if not level or line.indent != level:
            _error(line, "Bindings entries must share indentation", "READABLE_INDENTATION")
        text = line.text
        if text.startswith("Schedule ") and text.endswith("."):
            if schedule is not None:
                _error(line, "Duplicate Schedule declaration")
            schedule = text[9:-1]
            if not re.fullmatch(_IDENTIFIER, schedule):
                _error(line, "Schedule must be a core identifier")
            _reserve([schedule], line)
        elif text.startswith("Using ") and text.endswith("."):
            if metadata is not None:
                _error(line, "Duplicate Using declaration")
            metadata = text[6:-1]
            if not re.fullmatch(rf"language {_STRING} core {_STRING} schema {_STRING}(?: uses {_STRING})*", metadata):
                _error(line, "Expected the typed core Using declaration")
            _lex_at(metadata, line)
        elif text.startswith(("input ", "opening ")) and text.endswith(";"):
            try:
                parsed = parse(f'schedule InputCheck language "l" core "c" schema "s" {{ {text} }}')
            except ParseError as error:
                raise ParseError(error.code, error.message, line.span) from None
            if len(parsed["declarations"]) != 1:
                _error(line, "Expected one typed declaration per supporting line")
            declaration = parsed["declarations"][0]
            key = declaration["name"]
            _reserve([key], line)
            if key in typed_names:
                _error(line, f"Duplicate name: {key}", "READABLE_DUPLICATE_NAME")
            typed_names.add(key)
            if declaration["kind"] == "opening":
                openings.add(key)
            declarations.append((text, line.span))
        else:
            kind = text.split(" ", 1)[0]
            if kind not in _MAPPINGS or not text.endswith("."):
                _error(line, "Unsupported supporting declaration")
            separator, target_pattern = _MAPPINGS[kind]
            match = re.fullmatch(rf"({_STRING}){separator}(.+)", text[len(kind) + 1:-1])
            if not match or not target_pattern.fullmatch(match[2]):
                _error(line, f"Invalid {kind} mapping")
            label, target = _literal(match[1], line), match[2]
            _fresh_name(label, mappings[kind], line)
            _reserve(target.split("."), line)
            mappings[kind][label] = target
            if kind == "Input":
                input_spans[label] = line.span
                paths.append((target.split(".", 1)[0], typed_names, line))
            elif kind == "Closing":
                paths.append((target, openings, line))
    for key, known, line in paths:
        if key not in known:
            _error(line, f"Unknown input or opening: {key}", "READABLE_UNKNOWN_NAME")
    if schedule is None or metadata is None:
        _error(heading, "Bindings must explicitly declare Schedule and Using versions")
    return _Config(schedule, metadata, declarations, mappings, input_spans)


@dataclass
class _Lowering:
    config: _Config
    output: list[tuple[str, dict]]
    policies: list[dict] = field(default_factory=list)
    counters: dict[str, int] = field(default_factory=dict)

    def generated(self, kind: str) -> str:
        counter = self.counters.get(kind, 0)
        self.counters[kind] = counter + 1
        return f"rv2_{kind}_{counter}"

    def emit(self, text: str, line: Line):
        self.output.append((text, line.span))

    def row(self, label, values, rows, line):
        _fresh_name(label, values, line)
        _fresh_name(label, rows, line)
        name = self.generated("row")
        return name, {**rows, label: name}

    def expression(self, text, line, values, rows, depth=0) -> str:
        if depth > 96:
            _error(line, "Readable expression nesting exceeds 96", "RESOURCE_LIMIT")
        text = text.strip()

        def lower(operand, scope=rows):
            return self.expression(operand, line, values, scope, depth + 1)

        if _group(text):
            return lower(text[1:-1])
        if text.startswith("record of "):
            fields, keys, rest = [], set(), text[10:]
            while rest is not None:
                split = _split_phrase(rest, ",")
                item, rest = split if split else (rest, None)
                label, value = _split_phrase(item.strip(), " as ") or (item.strip(), item.strip())
                key = _find(self.config.mappings["Field"], label, line)
                if key in keys:
                    _error(line, f"Duplicate record key: {key}", "READABLE_DUPLICATE_NAME")
                keys.add(key)
                fields.append(f"{key}: {lower(value)}")
            return "{ " + ", ".join(fields) + " }"
        if text.startswith("the lesser of "):
            left, right = _parts(text[14:], " and ", line)
            return f"min({lower(left)}, {lower(right)})"
        if text.startswith(("the start of ", "the end of ")):
            key = text.split(" ")[1]
            return f"({lower(text[len(key) + 8:])}).{key}"
        if text.startswith("the number of items in "):
            return f"sum({lower(text[23:])}, rv2_item => 1)"
        if text.startswith(("select each ", "every ")):
            select = text.startswith("select each ")
            label, tail = _parts(text[12:] if select else text[6:], " in ", line)
            source, predicate = _parts(tail, " where " if select else " satisfies ", line)
            collection = lower(source)
            binder, scope = self.row(label, values, rows, line)
            condition = lower(predicate, scope)
            if select:
                return f"filter({collection}, {binder} => {condition})"
            return f"(sum({collection}, {binder} => if {condition} then 0 else 1) == 0)"
        if text.startswith(("the total ", "the list of ")):
            total = text.startswith("the total ")
            value, tail = _parts(text[10:] if total else text[12:], " for each ", line)
            label, source = _parts(tail, " in ", line)
            collection = lower(source)
            binder, scope = self.row(label, values, rows, line)
            function = "sum" if total else "map"
            return f"{function}({collection}, {binder} => {lower(value, scope)})"
        if text.startswith("convert "):
            amount, tail = _parts(text[8:], " from EUR to USD on ", line)
            date, quote = _parts(tail, " using ", line)
            return f"convert_eur_to_usd({lower(amount)}, {lower(date)}, {lower(quote)})"
        rounding = _split_phrase(text, " rounded to USD cents using ")
        if rounding:
            amount, rule = rounding
            if rule == "half-even":
                function = "quantize"
            elif rule.startswith("half-even under "):
                function = _find(self.config.mappings["Policy"], rule[16:], line)
            else:
                _error(line, "Expected half-even rounding, with an optional mapped policy")
            return f'{function}({lower(amount)}, USD 0.01, "half_even")'
        if text.endswith(" is a calendar month"):
            return f"is_calendar_month({lower(text[:-20])})"
        if text.endswith(" has documented text"):
            return f'(get_or({lower(text[:-20])}, "") != "")'
        if text.endswith(" calendar months"):
            date, amount = _parts(text[:-16], " advanced by ", line)
            return f'add_calendar_months({lower(date)}, {lower(amount)}, "reject_invalid_day")'
        if _split_phrase(text, " is unique within "):
            label, source = _parts(text, " is unique within ", line)
            key = _find(self.config.mappings["Column"], label, line)
            collection = lower(source)
            if len(collection) > 16384:
                _error(line, "Unique collection expansion exceeds 16384 Unicode scalars", "RESOURCE_LIMIT")
            return (f"(sum({collection}, rv2_unique_row => if "
                    f"sum(filter({collection}, rv2_unique_other => rv2_unique_other.{key} == rv2_unique_row.{key}), "
                    "rv2_item => 1) == 1 then 0 else 1) == 0)")
        for operators in _BINARY:
            split = _last_split(text, operators)
            if split is None:
                continue
            left, operator, right = split
            lhs, rhs = lower(left), lower(right)
            if operator in {"in_period", "concat"}:
                return f"{operator}({lhs}, {rhs})"
            return f"({lhs} {operator} {rhs})"
        if text in values:
            return values[text]
        if text in rows:
            return rows[text]
        if match := re.fullmatch(rf"({_NUMBER})%", text):
            number = match[1]
            return f"({number if '.' in number else number + '.0'} / 100)"
        if re.fullmatch(rf"(?:-? *{_NUMBER}|-? *[A-Z]{{3}} +{_NUMBER}|[A-Z]{{3}} +- *{_NUMBER}|true|false)", text):
            return text
        if re.fullmatch(rf"(?:date )?{_STRING}", text):
            _literal(text[5:] if text.startswith("date ") else text, line)
            return text
        if projection := _split_phrase(text, "'s "):
            row, column = projection
            binder = _find(rows, row, line)
            key = _find(self.config.mappings["Column"], column, line)
            return f"{binder}.{key}"
        if not text:
            _error(line, "Expected an expression")
        return _find(values, text, line)

    def block(self, lines, values, rows, kind, depth=0):
        if not lines:
            return
        if depth > 64:
            _error(lines[0], "Readable block nesting exceeds 64", "RESOURCE_LIMIT")
        index, level = 0, lines[0].indent
        while index < len(lines):
            line = lines[index]
            if line.indent != level:
                _error(line, "Statements in a block must share indentation", "READABLE_INDENTATION")
            end = index + 1
            if line.text.endswith(":"):
                while end < len(lines) and lines[end].indent > level:
                    end += 1
                if end == index + 1:
                    _error(line, "Expected an indented nonempty block", "READABLE_INDENTATION")
            self.statement(line, lines[index + 1:end], values, rows, kind, depth)
            index = end

    def statement(self, line, body, values, rows, kind, depth):
        text = line.text

        def lower(operand):
            return self.expression(operand, line, values, rows)

        if text.startswith("Check each ") and text.endswith(":"):
            if kind == "build":
                _error(line, "Check each requires a declaration scope")
            label, source = _parts(text[11:-1], " in ", line)
            name = self.generated("check")
            collection = lower(source)
            binder, scope = self.row(label, values, rows, line)
            self.emit(f"define {name} = for each {binder} in {collection} {{", line)
            self.block(body, dict(values), scope, "check", depth + 1)
            # The synthetic yield and closing line belong to the Check each.
            self.emit("yield true;", line)
            self.emit("};", line)
            return
        if text.startswith("For settlement with ") and text.endswith(":"):
            if kind != "main":
                _error(line, "For settlement must appear in the main schedule")
            name = self.generated("value")
            participant = _find(values, text[20:-1], line)
            self.emit(f"define {name} : Id<Participant> = {participant};", line)
            self.block(body, dict(values), rows, "settlement", depth + 1)
            return
        if not text.endswith((".", ":")):
            _error(line, "Expected a period-terminated statement or a colon block")
        core = text[:-1]
        if text.startswith("Require ") and text.endswith("."):
            condition, diagnostic = _parts(core[8:], " or fail ", line)
            _literal(diagnostic, line)
            self.emit(f"require {lower(condition)} else {diagnostic};", line)
            return
        if kind == "check":
            _error(line, "Check each allows only requirements and nested checks")
        if text.startswith("Incorporate policy ") and text.endswith("."):
            if kind != "main":
                _error(line, "Incorporation requires the top-level calculation")
            raw = core[19:]
            policy_id = _literal(raw, line)
            if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._/-]*@[A-Za-z0-9][A-Za-z0-9._-]*", policy_id):
                _error(line, "Policy identity must be an explicit identifier@version")
            if any(item["policy_id"] == policy_id for item in self.policies):
                _error(line, "Duplicate incorporated policy")
            self.emit(f"define incorporated_policy_{len(self.policies)} : Text = {_quote(policy_id)};", line)
            self.policies.append({"policy_id": policy_id, "span": dict(line.span)})
            return
        if text.startswith("Report ") and text.endswith("."):
            if kind not in {"main", "settlement"}:
                _error(line, "Reports require the top-level calculation")
            label, value = _split_phrase(core[7:], " as ") or (core[7:], core[7:])
            key = _find(self.config.mappings["Field"], label, line)
            self.emit(f"emit {_quote(key)} = {lower(value)};", line)
            return
        if text.startswith("Closing ") and text.endswith("."):
            if kind not in {"main", "settlement"}:
                _error(line, "Closing statements require the top-level calculation")
            label, value = _parts(core[8:], " is ", line)
            key = _find(self.config.mappings["Closing"], label, line)
            self.emit(f"closing {key} = {lower(value)};", line)
            return
        if text.startswith("Yield "):
            _error(line, "Yield must appear last in a build block")
        definition = _first_split(core, ((" is ", "is"), (" are ", "are")))
        if definition is None:
            _error(line, "Expected a definition or a supported statement")
        label, copula, value = definition
        _fresh_name(label, values, line)
        _fresh_name(label, rows, line)
        name = self.generated("value")
        if text.endswith(":"):
            if copula != "are" or not value.startswith("built for each "):
                _error(line, "Expected a built for each definition")
            row_label, source = _parts(value[15:], " in ", line)
            collection = lower(source)
            binder, scope = self.row(row_label, values, rows, line)
            self.emit(f"define {name} = for each {binder} in {collection} {{", line)
            yield_line = body[-1]
            if not yield_line.text.startswith("Yield ") or not yield_line.text.endswith(".") or yield_line.indent != body[0].indent:
                _error(yield_line, "Built collection must end with an indented Yield expression")
            local_values = dict(values)
            self.block(body[:-1], local_values, scope, "build", depth + 1)
            value = self.expression(yield_line.text[6:-1], yield_line, local_values, scope)
            self.emit(f"yield {value};", yield_line)
            self.emit("};", line)
        else:
            self.emit(f"define {name} = {lower(value)};", line)
        values[label] = name


def _continued(lines: list[Line]) -> list[Line]:
    """Assemble indented physical continuations without changing rule origins."""
    result = []
    for line in lines:
        if not result or result[-1].text.endswith((".", ":")) or line.indent <= result[-1].indent:
            result.append(line)
            continue
        head = result[-1]
        result[-1] = Line(f"{head.text} {line.text}", head.indent,
                          {**head.span, "end": line.span["end"]})
    return result


def expand_v2(lines: list[Line]) -> Expansion:
    title, marker = lines[:2]
    for line in (title, marker):
        if line.indent:
            _error(line, "Title and syntax marker must start in column one", "READABLE_INDENTATION")
    footers = [index for index, line in enumerate(lines) if line.text == "Bindings:"]
    if len(footers) != 1:
        _error(title, "Exactly one explicit Bindings: footer is required")
    footer_index = footers[0]
    footer = lines[footer_index]
    if footer.indent:
        _error(footer, "Bindings must start in column one", "READABLE_INDENTATION")
    preflight = [index for index, line in enumerate(lines[2:footer_index], 2)
                 if line.text == "Before settlement:"]
    if len(preflight) > 1:
        _error(lines[preflight[1]], "Only one Before settlement block is permitted")
    main_end = preflight[0] if preflight else footer_index
    main = lines[2:main_end]
    if not main:
        _error(title, "At least one readable rule is required")
    if main[0].indent:
        _error(main[0], "Top-level rules must start in column one", "READABLE_INDENTATION")
    config = _footer(footer, lines[footer_index + 1:])
    values = config.mappings["Input"]
    lowering = _Lowering(config, [(f"schedule {config.schedule} {config.metadata} {{", title.span),
                                  *config.declarations])
    if preflight:
        heading = lines[main_end]
        checks = lines[main_end + 1:footer_index]
        if heading.indent or not checks or not checks[0].indent:
            _error(heading, "Before settlement needs a top-level heading and indented rules", "READABLE_INDENTATION")
        lowering.block(_continued(checks), dict(values), {}, "before")
    lowering.block(_continued(main), dict(values), {}, "main")
    lowering.emit("}", lines[-1])
    return Expansion("\n".join(text for text, _ in lowering.output),
                     tuple(span for _, span in lowering.output), tuple(lowering.policies),
                     dict(values), {}, {}, {"bindings": config.input_spans, "iterations": {}, "settlements": {}})
