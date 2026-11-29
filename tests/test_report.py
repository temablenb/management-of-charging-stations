import pytest

from mas.comparison import BETTER, METRICS, NEUTRAL, WORSE, ComparisonRow
from mas.report import ReportRow, format_pct, report_rows, conclusions

SPEC = {spec.key: spec for spec in METRICS}


class FakeSource:
    def __init__(self, *rows):
        self._rows = list(rows)

    def rows(self):
        return self._rows


def row(key, baseline, mas):
    return ComparisonRow(SPEC[key], baseline, mas)


def rows_of(*triples):
    return report_rows(FakeSource(*(row(*triple) for triple in triples)))


def test_rows_follow_source_order():
    rows = rows_of(("overload_ticks", 10, 0), ("energy_kwh", 100, 110))
    assert [item.key for item in rows] == ["overload_ticks", "energy_kwh"]


def test_lower_is_better_improvement():
    item = rows_of(("overload_ticks", 10, 0))[0]
    assert item.verdict == BETTER
    assert item.delta_pct == pytest.approx(-100.0)


def test_share_is_shown_in_percent():
    item = rows_of(("deadline_met_share", 0.8, 0.9))[0]
    assert item.baseline == pytest.approx(80.0)
    assert item.mas == pytest.approx(90.0)
    assert item.delta == pytest.approx(10.0)
    assert item.mas_text == "90.0"


def test_zero_baseline_has_no_percent():
    item = rows_of(("overload_ticks", 0, 5))[0]
    assert item.delta_pct is None
    assert item.verdict == WORSE
    assert format_pct(None) == "—"


def test_neutral_metric_has_neutral_verdict():
    assert rows_of(("revenue_rub", 100, 120))[0].verdict == NEUTRAL


def test_sub_item_label_is_marked():
    assert rows_of(("purchase_cost_rub", 10, 8))[0].label.startswith("— ")


def test_format_pct_has_sign():
    assert format_pct(-37.54) == "-37.5 %"
    assert format_pct(12.0) == "+12.0 %"


def test_delta_text_is_signed():
    assert rows_of(("overload_ticks", 10, 0))[0].delta_text == "-10"
    assert rows_of(("deadline_met_share", 0.8, 0.9))[0].delta_text == "+10.0"


def test_conclusions_count_verdicts():
    rows = rows_of(
        ("overload_ticks", 10, 0), ("energy_kwh", 100, 100),
        ("margin_rub", 10, 5), ("revenue_rub", 1, 2),
    )
    first = conclusions(rows)[0]
    assert "1 из 3" in first and "хуже по 1" in first


def test_conclusions_overload_eliminated():
    sentences = conclusions(rows_of(("overload_ticks", 10, 0)))
    assert any("устранены" in sentence for sentence in sentences)


def test_conclusions_cost_decrease_in_percent():
    sentences = conclusions(rows_of(("operator_cost_rub", 1000, 800)))
    assert any("снизились на 20.0 %" in sentence for sentence in sentences)


def test_conclusions_cost_from_zero_has_no_percent():
    sentences = conclusions(rows_of(("operator_cost_rub", 0, 50)))
    assert any("выросли: с 0 до 50 руб" in sentence for sentence in sentences)


def test_conclusions_skip_missing_metrics():
    assert len(conclusions(rows_of(("energy_kwh", 1, 1)))) == 1