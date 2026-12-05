import csv
import io

from mas.comparison import METRICS, ComparisonRow
from mas.export import CSV_HEADER, report_csv, report_html
from mas.report import report_rows

SPEC = {spec.key: spec for spec in METRICS}


class FakeSource:
    def __init__(self, *rows):
        self._rows = list(rows)

    def rows(self):
        return self._rows


def rows_of(*triples):
    return report_rows(FakeSource(*(ComparisonRow(SPEC[key], b, m) for key, b, m in triples)))


ROWS = rows_of(("overload_ticks", 10, 0), ("margin_rub", 10, 5), ("revenue_rub", 1, 2))


def test_csv_has_header_and_row_per_metric():
    lines = report_csv(ROWS).splitlines()
    assert len(lines) == 1 + len(ROWS)
    assert lines[0].startswith("Показатель;Ед.;")


def test_csv_uses_decimal_comma():
    text = report_csv(rows_of(("deadline_met_share", 0.8, 0.9)))
    assert "80,0;90,0" in text


def test_csv_rows_have_same_column_count():
    parsed = list(csv.reader(io.StringIO(report_csv(ROWS)), delimiter=";"))
    assert {len(line) for line in parsed} == {len(CSV_HEADER)}


def test_html_escapes_title():
    html = report_html(ROWS, "A<B")
    assert "A&lt;B" in html and "<title>A<B" not in html


def test_html_marks_better_and_worse_cells():
    html = report_html(ROWS, "Отчёт")
    assert "class='num better'" in html and "class='num worse'" in html


def test_html_includes_note_and_chart():
    html = report_html(ROWS, "Отчёт", note="Среднее по 3 прогонам", chart_html="<div id='chart'></div>")
    assert "Среднее по 3 прогонам" in html and "<div id='chart'></div>" in html