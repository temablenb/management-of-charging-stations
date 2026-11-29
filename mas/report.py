"""Таблица отчёта и выводы по сравнению мультиагентной системы с базовым сценарием."""

from dataclasses import dataclass

from mas.comparison import BETTER, NEUTRAL, WORSE, MetricSpec, format_delta, format_value

EPSILON = 1e-9


@dataclass(frozen=True)
class ReportRow:
    """Строка отчёта: значения показателя и его изменение (доли выражены в процентах)."""

    key: str
    label: str
    unit: str
    baseline: float
    mas: float
    delta: float
    delta_pct: float | None
    verdict: str
    baseline_text: str
    mas_text: str
    delta_text: str
    change_text: str


def _shown(spec: MetricSpec, value: float) -> float:
    """Доля успевших хранится долей, а в отчёте показывается в процентах."""
    return value * 100.0 if spec.unit == "%" else value


def format_pct(value: float | None) -> str:
    """Изменение в процентах со знаком; прочерк, если базовое значение нулевое."""
    if value is None:
        return "—"
    return f"{value:+.1f} %"


def _label(spec: MetricSpec) -> str:
    text = spec.label.strip()
    return f"— {text}" if spec.label.startswith(" ") else text


def report_rows(source) -> list[ReportRow]:
    """Строки отчёта из Comparison или любого объекта с методом rows()."""
    result = []
    for row in source.rows():
        spec = row.spec
        baseline, mas = _shown(spec, row.baseline), _shown(spec, row.mas)
        delta = mas - baseline
        result.append(ReportRow(
            key=spec.key, label=_label(spec), unit=spec.unit,
            baseline=baseline, mas=mas, delta=delta, delta_pct=row.delta_pct,
            verdict=row.verdict,
            baseline_text=format_value(spec, row.baseline),
            mas_text=format_value(spec, row.mas),
            delta_text=f"{delta:+.{spec.decimals}f}",
            change_text=format_delta(row),
        ))
    return result