"""Readable statements lower through the real compiler and certificate path."""
from pathlib import Path
import tempfile
import unittest

from spl_compiler.certification import default_link
from spl_compiler.codecs import DataError, exact, read_json, write_json
from spl_compiler.lean_tools import ROOT, lean
from spl_compiler.parser import ParseError
from spl_compiler.readable import expand_readable
from spl_compiler.verification import certify, run


EXAMPLES = ROOT / "docs/spl/examples/readable-review"


class ReadableReviewTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="spl-readable-review-")
        self.addCleanup(temporary.cleanup)
        self.work = Path(temporary.name)

    def expansion(self, source):
        expanded = self.work / "expanded.spl"
        lean(["--run", ROOT / "SPL/Main.lean", "expand", source, expanded])
        reference = expand_readable(source.read_text(encoding="utf-8"), str(source))
        self.assertEqual(expanded.read_text(encoding="utf-8"), reference.source)
        return reference.source

    def release(self, name, mode="single"):
        source = EXAMPLES / f"{name}.spl"
        link = self.work / "link.json"
        write_json(link, default_link())
        bundle = self.work / "bundle"
        certify(source, bundle, link=link, mode=mode)
        return bundle

    def test_first_light_rules_with_month_boundary(self):
        bundle = self.release("first-light")
        sample = EXAMPLES / "first-light.inputs.json"
        result = run(bundle, sample)
        self.assertEqual(result["status"], "calculated")
        self.assertEqual(result["emissions"]["recipient"], "Avery Reed")
        self.assertEqual(exact(result["emissions"]["participation"]), exact("0.11"))

        bad = read_json(sample)
        bad["inputs"]["receipts"].append({**bad["inputs"]["receipts"][0],
                                         "original_receipt_id": "apr-probe", "settlement_date": "2026-04-01"})
        path = self.work / "period.json"
        for period in [{"start": "2026-03-01", "end": "2026-05-01"},
                       {"start": "2026-03-05", "end": "2026-04-05"}]:
            with self.subTest(period=period):
                bad["inputs"]["period"] = period
                write_json(path, bad)
                result = run(bundle, path)
                self.assertEqual(result["diagnostics"], [{"code": "READABLE_CALENDAR_MONTH_REQUIRED"}])
                self.assertEqual((result["emissions"], result["closing"]), ({}, {}))

    def test_quiet_bay_retains_report_fields_and_advance_carry(self):
        bundle = self.release("quiet-bay", mode="series")
        result = run(bundle, EXAMPLES / "quiet-bay.inputs.json")
        self.assertEqual(result["status"], "calculated")
        first, second = result["periods"]
        self.assertEqual(exact(first["closing"]["ledger"]["balance"]), 10)
        self.assertEqual(exact(second["emissions"]["participation"]["payable"]), 5)
        self.assertEqual(exact(result["closing"]["ledger"]["balance"]), 0)

    def test_north_harbor_writes_the_same_core_in_both_frontends(self):
        core = self.expansion(EXAMPLES / "north-harbor-fx.spl")
        self.assertIn("sum(domestic, row => (row.amount))", core)
        self.assertIn("sum(converted, row => (row.usd))", core)
        self.assertIn('quantize((exact_royalty), USD 0.01, "half_even")', core)

    def test_named_checks_are_expanded_inside_the_collection_and_keep_spans(self):
        source = self.work / "collection.spl"
        source.write_text('''Participation Schedule for Example
For each Receipt:
  Check Positive receipt.
  Report by Receipt as Receipt Amount.
Number of Receipts is the number of Receipt.
Report Receipt Count as Number of Receipts.
Report Example Text as "This is a label, rounded to USD cents using half-even.".

Appendix:
Validation Positive receipt:
  Require Receipt Amount is greater than USD 0 or fail "INVALID_AMOUNT".

Bindings:
  Schedule Example.
  Using language "spl/0.1-draft" core "spl-core/0.1-draft" schema "spl-data/0.1-draft".
  input receipts: List<Money<USD>>;
  Iterate "Receipt" as item in receipts into detail.
  Bind "Receipt Amount" to item.
  Bind "Number of Receipts" to receipt_count.
  Field "Receipt Count" as count.
  Field "Example Text" as note.
''', encoding="utf-8")
        core = self.expansion(source)
        self.assertIn('require (item) > USD 0 else "INVALID_AMOUNT";', core)
        self.assertIn('define receipt_count = sum(receipts, item => 1);', core)
        self.assertIn('emit "note" = "This is a label, rounded to USD cents using half-even.";', core)
        origins = read_json(self.work / "expanded.spl.map.json")["origins"]
        guard = next(i for i, line in enumerate(core.splitlines()) if "INVALID_AMOUNT" in line)
        self.assertEqual(origins[guard]["line"], 11)

        unused = source.read_text(encoding="utf-8").replace("  Check Positive receipt.\n", "")
        source.write_text(unused, encoding="utf-8")
        with self.assertRaisesRegex(ParseError, "Unused validation group"):
            expand_readable(unused)
        with self.assertRaisesRegex(DataError, "Unused validation group"):
            lean(["--run", ROOT / "SPL/Main.lean", "expand", source, self.work / "invalid.spl"])
