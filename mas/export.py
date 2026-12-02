"""Выгрузка отчёта в CSV и HTML."""

import csv
import io
from html import escape

from mas.comparison import BETTER, EQUAL, NEUTRAL, WORSE
from mas.report import ReportRow, format_pct

CSV_HEADER = ["Показатель", "Ед.", "Базовый", "Мультиагентная", "Изменение", "Изменение, %", "Итог"]
VERDICT_TEXT = {BETTER: "лучше", WORSE: "хуже", EQUAL: "без изменений", NEUTRAL: "—"}
CELL_CLASS = {BETTER: "better", WORSE: "worse"}
STYLE = (
    "body{font-family:Arial,sans-serif;margin:24px}"
    "table{border-collapse:collapse}"
    "th,td{border:1px solid #999;padding:4px 10px}"
    "th{background:#eee}"
    ".num{text-align:right}"
    ".better{background:#d9f2e3}"
    ".worse{background:#f8d9dc}"
)


def _comma(text: str) -> str:
    """Десятичная запятая: так CSV открывается в русской версии Excel."""
    return text.replace(".", ",")


def report_csv(rows: list[ReportRow]) -> str:
    """CSV с разделителем «;». Сохраняй в кодировке utf-8-sig, чтобы Excel распознал русский текст."""
    buffer = io.StringIO()
    writer = csv.writer(buffer, delimiter=";", lineterminator="\r\n")
    writer.writerow(CSV_HEADER)
    for row in rows:
        writer.writerow([
            row.label, row.unit, _comma(row.baseline_text), _comma(row.mas_text),
            _comma(row.delta_text), _comma(format_pct(row.delta_pct)), VERDICT_TEXT[row.verdict],
        ])
    return buffer.getvalue()


def report_html(rows: list[ReportRow], title: str, note: str = "", chart_html: str = "") -> str:
    """Самостоятельная HTML-страница с таблицей; chart_html вставляется под таблицей как есть."""
    body = []
    for row in rows:
        change_class = " ".join(filter(None, ["num", CELL_CLASS.get(row.verdict, "")]))
        body.append(
            f"<tr><td>{escape(row.label)}</td><td>{escape(row.unit)}</td>"
            f"<td class='num'>{escape(row.baseline_text)}</td>"
            f"<td class='num'>{escape(row.mas_text)}</td>"
            f"<td class='{change_class}'>{escape(row.change_text)}</td></tr>"
        )
    note_html = f"<p>{escape(note)}</p>" if note else ""
    return (
        '<!DOCTYPE html>\n<html lang="ru"><head><meta charset="utf-8">'
        f"<title>{escape(title)}</title><style>{STYLE}</style></head><body>"
        f"<h1>{escape(title)}</h1>{note_html}"
        "<table><thead><tr><th>Показатель</th><th>Ед.</th><th>Базовый</th>"
        "<th>Мультиагентная</th><th>Изменение</th></tr></thead><tbody>"
        + "".join(body)
        + "</tbody></table>"
        + chart_html
        + "</body></html>"
    )