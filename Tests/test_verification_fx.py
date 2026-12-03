"""Focused type admission and independent financial controls for checked FX."""
from copy import deepcopy
from fractions import Fraction
from pathlib import Path
import tempfile
import unittest

from spl_compiler.codecs import DataError, exact, read_json, write_json
from spl_compiler.lean_tools import ROOT, preflight_schedule
from spl_compiler.source_verification import check_source
from spl_compiler.verification import certify, run


SOURCE = ROOT / "cases/verification-fx/north-harbor.spl"
EXAMPLES = ROOT / "docs/spl/examples/readable-review"


def receipt(receipt_id, amount, currency):
    return {"id": receipt_id, "receipt_date": "2026-03-10", "eligible": True,
            "source_ref": "source:" + receipt_id, "amount": {"value": amount, "currency": currency}}


class VerificationFXTests(unittest.TestCase):
    def test_mixed_currency_arithmetic_and_wrong_conversion_source_are_rejected(self):
        source = SOURCE.read_text(encoding="utf-8")
        controls = {
            "UNSUPPORTED_CURRENCY": source.replace(' uses "spl.fx.eur-usd/1"', ""),
            "TYPE_MISMATCH": source.replace("Domestic USD Gross plus Converted USD Gross",
                                          "Domestic USD Gross plus sum(eur_receipts, row => row.amount)"),
        }
        with tempfile.TemporaryDirectory(prefix="spl-fx-admission-") as directory:
            path = Path(directory) / "probe.spl"
            for code, invalid in controls.items():
                with self.subTest(code=code):
                    path.write_text(invalid, encoding="utf-8")
                    with self.assertRaises(DataError) as caught:
                        check_source(path)
                    self.assertEqual(caught.exception.code, code)
                    with self.assertRaises(DataError) as caught:
                        preflight_schedule(path)
                    self.assertEqual(caught.exception.code, code)

            path.write_text(source.replace("convert_eur_to_usd(r.amount,",
                                           "convert_eur_to_usd(USD 1,"), encoding="utf-8")
            with self.assertRaises(DataError) as caught:
                check_source(path)
            self.assertEqual(caught.exception.code, "TYPE_MISMATCH")
            with self.assertRaises(DataError) as caught:
                preflight_schedule(path)
            self.assertEqual(caught.exception.code, "TYPE_MISMATCH")

    def test_readable_v2_certified_settlement_and_quote_admission(self):
        source = EXAMPLES / "north-harbor-fx-v2.spl"
        facts = read_json(EXAMPLES / "north-harbor-fx.inputs.json")
        with tempfile.TemporaryDirectory(prefix="spl-fx-v2-") as directory:
            root = Path(directory)
            bundle = root / "bundle"
            bindings = root / "facts.json"
            certify(source, bundle)
            for label, domestic, gross, royalty in (("mixed", True, 150, 15), ("EUR only", False, 110, 11)):
                with self.subTest(label=label):
                    sample = deepcopy(facts)
                    if not domestic:
                        sample["inputs"]["usd_receipts"] = []
                    write_json(bindings, sample)
                    result = run(bundle, bindings)
                    self.assertEqual(result["status"], "calculated", result)
                    self.assertEqual(result["diagnostics"], [])
                    self.assertEqual(result["closing"], {})
                    statement = result["emissions"]["payable"]
                    self.assertEqual(exact(statement["gross"]), gross)
                    self.assertEqual(exact(statement["payable"]), royalty)

            quote, = facts["inputs"]["quotes"]
            for case, extra, reason in (
                ("wrong direction", [{**quote, "from_currency": "USD", "to_currency": "EUR"}],
                 "FX_QUOTE_DIRECTION"),
                ("valid and reversed", [quote, {**quote, "id": "nh-q2", "from_currency": "USD",
                                                 "to_currency": "EUR"}], "NH_FX_QUOTE_AMBIGUOUS"),
            ):
                with self.subTest(case=case):
                    sample = deepcopy(facts)
                    sample["inputs"]["quotes"] = extra
                    write_json(bindings, sample)
                    blocked = run(bundle, bindings)
                    self.assertEqual(blocked["status"], "blocked", blocked)
                    self.assertEqual(blocked["diagnostics"], [{"code": reason}])
                    self.assertEqual((blocked["emissions"], blocked["closing"]), ({}, {}))

    def test_certified_exact_fx_then_round_once_and_reject_unusable_quotes(self):
        quote = {"id": "nh-q1", "evidence_ref": "source:nh-q1", "effective_date": "2026-03-10",
                 "from_currency": "EUR", "to_currency": "USD", "usd_per_eur": "1.10"}
        inputs = {"agreement_id": "north-harbor", "imani_brooks_id": "imani-brooks",
                  "pool_id": "settlement-gross", "period": {"start": "2026-03-01", "end": "2026-04-01"},
                  "usd_receipts": [receipt("nh-usd-1", "40.05", "USD")],
                  "eur_receipts": [receipt("nh-eur-1", "100.00", "EUR")], "quotes": [quote]}

        # 100 × 1.10 + 40.05 = 150.05, and 10% gives 15.005.
        # At a half-cent the even cent is 15.00.
        with tempfile.TemporaryDirectory(prefix="spl-fx-verification-") as directory:
            work = Path(directory)
            bundle = work / "certificate"
            certify(SOURCE, bundle, mode="single")
            bindings = work / "bindings.json"
            write_json(bindings, {"inputs": inputs, "openings": {}})
            calculated = run(bundle, bindings)
            self.assertEqual(calculated["status"], "calculated", calculated)
            payout = calculated["emissions"]["payable"]
            self.assertEqual(exact(payout["gross"]), Fraction("150.05"))
            self.assertEqual(exact(payout["earned"]), Fraction("15.005"))
            self.assertEqual(exact(payout["payable"]), Fraction(15))
            valuation = calculated["emissions"]["eur_receipt_valuations"][0]
            self.assertEqual(exact(valuation["usd"]), Fraction(110))
            self.assertEqual(valuation["applied_quotes"][0]["id"], quote["id"])
            self.assertEqual(valuation["applied_quotes"][0]["effective_date"], quote["effective_date"])
            self.assertEqual(valuation["applied_quotes"][0]["from_currency"], "EUR")
            self.assertEqual(valuation["applied_quotes"][0]["to_currency"], "USD")
            self.assertEqual(calculated["closing"], {})

            controls = {
                "reversed": ([{**quote, "from_currency": "USD", "to_currency": "EUR"}], "FX_QUOTE_DIRECTION"),
                "missing": ([], "NH_FX_QUOTE_UNAVAILABLE"),
                "wrong-date": ([{**quote, "effective_date": "2026-03-11"}], "NH_FX_QUOTE_UNAVAILABLE"),
                "ambiguous": ([quote, {**quote, "id": "nh-q2"}], "NH_FX_QUOTE_AMBIGUOUS"),
            }
            for name, (quotes, code) in controls.items():
                with self.subTest(name=name):
                    write_json(bindings, {"inputs": {**inputs, "quotes": quotes}, "openings": {}})
                    blocked = run(bundle, bindings)
                    self.assertEqual(blocked["status"], "blocked", blocked)
                    self.assertEqual(blocked["diagnostics"], [{"code": code}])
                    self.assertEqual((blocked["emissions"], blocked["closing"]), ({}, {}))

            wrong_source = deepcopy(inputs)
            wrong_source["eur_receipts"][0]["amount"]["currency"] = "USD"
            write_json(bindings, {"inputs": wrong_source, "openings": {}})
            blocked = run(bundle, bindings)
            self.assertEqual(blocked["status"], "blocked", blocked)
            self.assertEqual(blocked["diagnostics"], [{"code": "UNSUPPORTED_CURRENCY"}])
