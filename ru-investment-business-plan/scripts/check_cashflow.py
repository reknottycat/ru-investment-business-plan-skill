#!/usr/bin/env python3
"""Validate the independent fictional cash-flow smoke model; no network or writes."""
import argparse
import copy
import json
from decimal import Decimal, InvalidOperation, localcontext
from pathlib import Path

EPS = Decimal("0.000001")
FIELDS = (
    "elapsed_years", "opening_cash", "cash_operating_before_wc_tax", "cash_tax",
    "capex_ex_vat", "delta_operating_nwc", "delta_vat_cash_tied_up",
    "financing_cash_flow", "project_fcf", "closing_cash",
)


def number(value, label):
    if not isinstance(value, str) or len(value) > 48:
        raise ValueError(f"{label}: bounded decimal string required")
    try:
        result = Decimal(value)
    except InvalidOperation:
        raise ValueError(f"{label}: invalid decimal") from None
    if not result.is_finite() or abs(result) > Decimal("1e15"):
        raise ValueError(f"{label}: out-of-range decimal")
    return result


def same(actual, expected, label):
    if abs(actual - expected) > EPS:
        raise ValueError(f"{label}: reported {actual}; expected {expected}")


def validate(case):
    if not isinstance(case, dict) or case.get("fictional") is not True:
        raise ValueError("fictional smoke model required; do not pass a live workbook")
    if (case.get("currency"), case.get("unit")) != ("RUB", "thousand"):
        raise ValueError("smoke model requires thousand RUB")
    rate = number(case.get("annual_discount_rate"), "discount rate")
    if not Decimal("-0.95") <= rate <= Decimal("10"):
        raise ValueError("discount rate outside test bounds")
    periods = case.get("periods")
    if not isinstance(periods, list) or not 2 <= len(periods) <= 120:
        raise ValueError("2 to 120 test periods required")
    npv = Decimal("0")
    last_t = last_close = None
    with localcontext() as ctx:
        ctx.prec = 34
        for i, row in enumerate(periods):
            if not isinstance(row, dict) or set(row) != set(FIELDS):
                raise ValueError(f"period {i}: complete known fields required")
            d = {f: number(row[f], f"period {i} {f}") for f in FIELDS}
            t = d["elapsed_years"]
            if (i == 0 and t != 0) or (i and t <= last_t) or t > 100:
                raise ValueError(f"period {i}: non-monotonic or invalid time")
            if d["cash_tax"] < 0 or d["capex_ex_vat"] < 0:
                raise ValueError(f"period {i}: tax and capex are nonnegative payments")
            fcf = (d["cash_operating_before_wc_tax"] - d["cash_tax"] - d["capex_ex_vat"]
                   - d["delta_operating_nwc"] - d["delta_vat_cash_tied_up"])
            same(d["project_fcf"], fcf, f"period {i} project FCF")
            if i:
                same(d["opening_cash"], last_close, f"period {i} opening cash link")
            close = d["opening_cash"] + fcf + d["financing_cash_flow"]
            same(d["closing_cash"], close, f"period {i} closing cash")
            last_t, last_close = t, close
            npv += fcf / ((1 + rate) ** t)
        same(number(case.get("expected_project_npv"), "benchmark NPV"), npv, "project NPV")
    return npv


def read_case(path):
    with path.open(encoding="utf-8") as stream:
        return json.load(stream)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", nargs="?", type=Path, help="explicit fictional case JSON")
    parser.add_argument("--self-test", action="store_true", help="check retained sample and four rejections")
    args = parser.parse_args()
    if args.self_test == (args.case is not None):
        parser.error("provide either --self-test or a fictional case path")
    try:
        if not args.self_test:
            npv = validate(read_case(args.case))
            print(f"PASS: project NPV {npv:.6f} thousand RUB; links hold")
            return
        positive = read_case(Path(__file__).resolve().parents[1] / "assets/synthetic-cashflow.json")
        npv = validate(positive)
        print(f"PASS positive: project NPV {npv:.6f} thousand RUB")
        for name, edit, reason in (
            ("bad closing cash", lambda x: x["periods"][1].update(closing_cash="64"), "closing cash"),
            ("broken period link", lambda x: x["periods"][1].update(opening_cash="21"), "opening cash link"),
            ("financing misclassified as FCF", lambda x: x["periods"][0].update(project_fcf="20"), "project FCF"),
            ("incorrect NPV", lambda x: x.update(expected_project_npv="25"), "project NPV"),
        ):
            bad = copy.deepcopy(positive)
            edit(bad)
            try:
                validate(bad)
            except ValueError as e:
                if reason not in str(e):
                    raise ValueError(f"{name} rejected for unexpected reason: {e}") from e
                print(f"PASS negative: {name} rejected ({e})")
            else:
                raise ValueError(f"{name} unexpectedly accepted")
    except (ValueError, OSError) as e:
        parser.exit(1, f"FAIL: {e}\n")


if __name__ == "__main__":
    main()
