"""Unit tests for src/cleaning.py and src/analytics.py (run: python -m pytest -q tests)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src import analytics as an  # noqa: E402
from src import cleaning as cl  # noqa: E402

BRANCHES = pd.DataFrame({"branch_id": ["B01", "B02"], "branch_name": ["Nairobi CBD", "Westlands"],
                         "county": ["Nairobi", "Nairobi"], "region": ["Nairobi", "Nairobi"]})
PRODUCTS = pd.DataFrame({"product_id": ["P001", "P002"], "product_name": ["Phone", "Charger"],
                         "category": ["Phones", "Accessories"], "list_price": [10000, 1000], "unit_cost": [8000, 500]})


def raw(**over):
    base = dict(order_id="O1", order_date="2026-01-05", branch="Nairobi CBD", customer_id="C1", product_id="P001",
                quantity=1.0, unit_price="10000", payment_method="M-Pesa", channel="In-store", on_promo=0)
    base.update(over)
    return base


def clean(rows):
    return cl.clean_sales(pd.DataFrame(rows), PRODUCTS, BRANCHES)


def test_duplicates_removed_and_logged():
    df, log = clean([raw(), raw()])
    assert len(df) == 1 and log["duplicates_removed"] == 1


def test_text_standardisation():
    df, _ = clean([raw(branch="  NAIROBI CBD  ", payment_method="mpesa")])
    assert df.loc[0, "branch"] == "Nairobi CBD" and df.loc[0, "payment_method"] == "M-Pesa"


@pytest.mark.parametrize("d", ["2026-03-04", "04/03/2026", "04 Mar 2026"])
def test_three_date_formats_parse_to_same_day(d):
    df, _ = clean([raw(order_date=d)])
    assert df.loc[0, "order_date"] == pd.Timestamp("2026-03-04")


def test_price_text_converted():
    df, _ = clean([raw(unit_price="KES 1,299.50")])
    assert df.loc[0, "unit_price"] == pytest.approx(1299.5)


def test_returns_kept_and_flagged_outliers_dropped():
    df, log = clean([raw(order_id="A", quantity=-1.0), raw(order_id="B", quantity=999.0), raw(order_id="C", quantity=np.nan)])
    assert list(df["order_id"]) == ["A"] and df.loc[0, "is_return"] == 1 and df.loc[0, "revenue"] < 0
    assert log["quantity_outliers_dropped"] == 1 and log["missing_quantity_dropped"] == 1


def test_missing_customer_becomes_guest_and_revenue_correct():
    df, _ = clean([raw(customer_id=np.nan, quantity=2.0, unit_price="500")])
    assert df.loc[0, "customer_id"] == "GUEST" and df.loc[0, "revenue"] == 1000
    assert df.loc[0, "gross_profit"] == pytest.approx(1000 - 2 * 8000)


def _sales_fixture():
    rows = []
    for i, (c, d, amt) in enumerate([("C1", "2026-11-25", 100), ("C1", "2026-11-20", 100), ("C2", "2026-01-10", 50),
                                     ("C3", "2026-11-28", 10), ("C3", "2026-10-01", 10), ("C3", "2026-09-01", 10)]):
        rows.append(dict(order_id=f"O{i}", order_date=pd.Timestamp(d), customer_id=c, revenue=amt, is_return=0))
    return pd.DataFrame(rows)


def test_rfm_basic_values():
    # needs >=5 customers to make quintiles; pad with extra customers
    s = _sales_fixture()
    extra = pd.DataFrame([dict(order_id=f"X{i}", order_date=pd.Timestamp("2026-06-01"), customer_id=f"Z{i}", revenue=5 + i, is_return=0) for i in range(6)])
    r = an.rfm_table(pd.concat([s, extra], ignore_index=True), "2026-12-01").set_index("customer_id")
    assert r.loc["C1", "recency_days"] == 6 and r.loc["C1", "frequency"] == 2 and r.loc["C1", "monetary"] == 200
    assert set(r[["R", "F", "M"]].stack().unique()) <= {1, 2, 3, 4, 5}


def test_compare_groups_detects_obvious_difference():
    rng = np.random.default_rng(0)
    res = an.compare_groups(rng.normal(10, 1, 200), rng.normal(8, 1, 200), "a", "b")
    assert res["welch_p"] < 1e-6 and res["cohens_d"] > 1.5 and res["median_diff_ci_low"] > 0


def test_six_dimension_audit_counts_known_defects():
    r = pd.DataFrame([raw(), raw(), raw(order_id="O2", unit_price="KES 9,000", order_date="05/01/2026", payment_method=np.nan)])
    a = cl.six_dimension_audit(r, PRODUCTS, BRANCHES).set_index("check")
    assert a.loc["exact duplicate rows", "failing_rows"] == 1
    assert a.loc["unit_price stored as text (contains 'KES')", "failing_rows"] == 1
    assert a.loc["payment_method missing", "failing_rows"] == 1
