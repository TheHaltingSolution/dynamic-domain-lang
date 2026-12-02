"""Integration checks for the opt-in Readable SPL 2 surface."""
from pathlib import Path
import tempfile
import unittest

from spl_compiler.certification import default_link
from spl_compiler.codecs import DataError, exact, read_json, write_json
from spl_compiler.lean_tools import ROOT, lean, preflight_schedule
from spl_compiler.parser import ParseError
from spl_compiler.readable import expand_readable
from spl_compiler.verification import certify, run


EXAMPLES = ROOT / "docs/spl/examples/readable-review"
HEADER = (
    "Participation Schedule for Readable Controls\n"
    "Readable SPL 2.\n"
)
FOOTER = (
    "Bindings:\n"
    "  Schedule ReadableControls.\n"
    '  Using language "spl/0.1-draft" core "spl-core/0.1-draft" schema "spl-data/0.1-draft".\n'
)


class ReadableV2Tests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="spl-readable-v2-")
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name)

    def source(self, main, bindings):
        path = self.work / "control.spl"
        path.write_text(HEADER + main + FOOTER + bindings, encoding="utf-8", newline="\n")
        return path

    def expand(self, source, *, exact_origins=False):
        target = self.work / "expanded.spl"
        lean(["--run", ROOT / "SPL/Main.lean", "expand", source, target])
        python = expand_readable(source.read_text(encoding="utf-8"), str(source))
        self.assertEqual(target.read_text(encoding="utf-8"), python.source)
        origins = read_json(self.work / "expanded.spl.map.json")["origins"]
        self.assertEqual([row["line"] for row in origins], [row["line"] for row in python.origins])
        if exact_origins:
            self.assertEqual(
                [tuple(span[key] for key in ("line", "column", "start", "stop")) for span in origins],
                [tuple(span[key] for key in ("line", "column", "start", "end")) for span in python.origins],
            )
        return python

    def test_fixtures_expand_in_both_frontends(self):
        for name in ("first-light", "quiet-bay", "north-harbor-fx"):
            with self.subTest(name=name):
                original = self.expand(EXAMPLES / f"{name}.spl")
                revised = self.expand(EXAMPLES / f"{name}-v2.spl")
                self.assertNotIn("rv2_value_", original.source)
                self.assertIn("rv2_value_", revised.source)

    def test_static_errors_keep_authored_locations(self):
        shared = (
            "  input participant: Id<Participant>;\n"
            '  Input "Participant" is participant.\n'
            '  Field "Output" as output.\n'
        )
        controls = {
            "unknown phrase": ("Report Output as Missing Value.\n", shared, 3),
            "duplicate value": ("Amount is 1.\nAmount is 2.\n", shared, 4),
            "input collision": ("Participant is 1.\n", shared, 3),
            "out of scope": ("For settlement with Participant:\n"
                             "  Private Value is 1.\n"
                             "Report Output as Private Value.\n", shared, 5),
            "before refers to result": ("Amount is 1.\nBefore settlement:\n"
                                        '  Require Amount is 1 or fail "NOT_AVAILABLE".\n', shared, 5),
            "generated prefix": ("Report Output as 1.\n", shared + "  input rv2_value_0: Bool;\n", 10),
            "footer injection": ("Report Output as 1.\n", shared +
                                 '  input flag: Bool; require false else "INJECTED";\n', 10),
        }
        for name, (main, bindings, line) in controls.items():
            with self.subTest(name=name):
                source = self.source(main, bindings)
                with self.assertRaises(ParseError) as python:
                    expand_readable(source.read_text(encoding="utf-8"), str(source))
                with self.assertRaises(DataError) as native:
                    lean(["--run", ROOT / "SPL/Main.lean", "expand", source, self.work / "invalid.spl"])
                self.assertEqual(python.exception.code, native.exception.code)
                self.assertEqual(python.exception.span["line"], line)
                self.assertEqual(native.exception.span["line"], line)

    def test_settlement_heading_requires_participant_type(self):
        source = self.source(
            "For settlement with Party:\n"
            "  Report Output as true.\n",
            "  input party: Id<Pool>;\n"
            '  Input "Party" is party.\n'
            '  Field "Output" as output.\n',
        )
        self.expand(source)
        with self.assertRaises(DataError) as error:
            preflight_schedule(source)
        self.assertEqual(error.exception.code, "TYPE_MISMATCH")
        self.assertEqual(error.exception.span["line"], 3)

    def test_indented_title_is_rejected_at_the_title(self):
        source = self.source("Value is 1.\n", "")
        authored = " " + source.read_text(encoding="utf-8")
        source.write_text(authored, encoding="utf-8", newline="\n")
        with self.assertRaises(ParseError) as python:
            expand_readable(authored, str(source))
        with self.assertRaises(DataError) as native:
            lean(["--run", ROOT / "SPL/Main.lean", "expand", source, self.work / "invalid.spl"])
        for diagnostic in (python.exception, native.exception):
            self.assertEqual(diagnostic.code, "READABLE_INDENTATION")
            self.assertEqual((diagnostic.span["line"], diagnostic.span["column"]), (1, 2))

    def test_nested_uniqueness_has_a_bounded_expansion(self):
        expression = "Rows"
        for _ in range(14):
            expression = f"Amount is unique within ({expression})"
        source = self.source(
            f'Require {expression} or fail "INVALID_ROWS".\n',
            "  input rows: List<{amount: Money<USD>}>;\n"
            '  Input "Rows" is rows.\n'
            '  Column "Amount" as amount.\n',
        )
        with self.assertRaises(ParseError) as python:
            expand_readable(source.read_text(encoding="utf-8"), str(source))
        with self.assertRaises(DataError) as native:
            lean(["--run", ROOT / "SPL/Main.lean", "expand", source, self.work / "invalid.spl"])
        for diagnostic in (python.exception, native.exception):
            self.assertEqual(diagnostic.code, "RESOURCE_LIMIT")
            self.assertEqual(diagnostic.span["line"], 3)

    def test_automatic_checks_run_in_order_and_keep_authored_origins(self):
        source = self.source(
            "Total is 1 plus 2 times 3.\n"
            "Report Output as Total.\n"
            "Before settlement:\n"
            "  Require Ready\n"
            '    or fail "NOT_READY".\n'
            "  Check each Row in Rows:\n"
            '    Require Row\'s Amount is greater than USD 0 or fail "BAD_AMOUNT".\n',
            "  input ready: Bool;\n"
            "  input rows: List<{amount: Money<USD>}>;\n"
            '  Input "Ready" is ready.\n'
            '  Input "Rows" is rows.\n'
            '  Column "Amount" as amount.\n'
            '  Field "Output" as output.\n',
        )
        expanded = self.expand(source, exact_origins=True)
        by_origin = list(zip(expanded.source.splitlines(), expanded.origins, strict=True))
        for code, authored_line in (("NOT_READY", 6), ("BAD_AMOUNT", 9)):
            origin, = (span for core, span in by_origin if code in core)
            self.assertEqual(origin["line"], authored_line)
            self.assertLess(expanded.source.index(code), expanded.source.index('emit "output"'))
        origin, = (span for core, span in by_origin if "NOT_READY" in core)
        authored = source.read_text(encoding="utf-8")
        self.assertEqual(authored[origin["start"]:origin["end"]], 'Require Ready\n    or fail "NOT_READY".')
        bundle = self.work / "bundle"
        bindings = self.work / "inputs.json"
        certify(source, bundle)
        for ready, amount, error in ((False, "0", "NOT_READY"), (True, "0", "BAD_AMOUNT"),
                                     (True, "1", None)):
            with self.subTest(ready=ready, amount=amount):
                write_json(bindings, {"inputs": {"ready": ready, "rows": [
                    {"amount": {"value": amount, "currency": "USD"}}
                ]}, "openings": {}})
                result = run(bundle, bindings)
                if error:
                    self.assertEqual(
                        (result["status"], result["diagnostics"], result["emissions"], result["closing"]),
                        ("blocked", [{"code": error}], {}, {}),
                    )
                else:
                    self.assertEqual(result["status"], "calculated")
                    self.assertEqual(exact(result["emissions"]["output"]), 7)

    def test_rewritten_schedules_preserve_legacy_results(self):
        link = self.work / "link.json"
        write_json(link, default_link())
        for name, mode in (("first-light", "single"), ("quiet-bay", "series")):
            with self.subTest(name=name):
                comparison = []
                for suffix in ("", "-v2"):
                    source = EXAMPLES / f"{name}{suffix}.spl"
                    bundle = self.work / source.stem
                    certify(source, bundle, link=link, mode=mode)
                    result = run(bundle, EXAMPLES / f"{name}.inputs.json")
                    self.assertEqual(result["status"], "calculated", result)
                    comparison.append({key: result[key] for key in
                                       ("status", "emissions", "closing", "diagnostics", "periods")
                                       if key in result})
                self.assertEqual(*comparison)
