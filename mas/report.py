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


def _overload_sentence(row: ReportRow) -> str:
    before, after = f"{row.baseline:.0f}", f"{row.mas:.0f}"
    if row.baseline < EPSILON and row.mas < EPSILON:
        return "Превышений лимита подстанции нет ни в одном из сценариев."
    if row.mas < EPSILON:
        return f"Превышения лимита подстанции устранены: было {before} тактов, стало 0."
    if row.verdict == BETTER:
        return f"Превышения лимита подстанции сократились с {before} до {after} тактов."
    return f"Превышения лимита подстанции не сократились: {before} → {after} тактов."


def _cost_sentence(row: ReportRow) -> str:
    before, after = f"{row.baseline:.0f}", f"{row.mas:.0f}"
    if abs(row.delta) < EPSILON:
        return "Затраты оператора в двух сценариях совпали."
    word = "снизились" if row.delta < 0 else "выросли"
    if row.delta_pct is None:
        return f"Затраты оператора {word}: с {before} до {after} руб."
    return f"Затраты оператора {word} на {abs(row.delta_pct):.1f} % (с {before} до {after} руб)."


def conclusions(rows: list[ReportRow]) -> list[str]:
    by_key = {row.key: row for row in rows}
    judged = [row for row in rows if row.verdict != NEUTRAL]
    better = sum(row.verdict == BETTER for row in judged)
    worse = sum(row.verdict == WORSE for row in judged)
    sentences = [
        f"Мультиагентная система лучше базового сценария по {better} из {len(judged)} "
        f"показателей, хуже по {worse}."
    ]
    if "overload_ticks" in by_key:
        sentences.append(_overload_sentence(by_key["overload_ticks"]))
    if "operator_cost_rub" in by_key:
        sentences.append(_cost_sentence(by_key["operator_cost_rub"]))
    if "deadline_met_share" in by_key:
        row = by_key["deadline_met_share"]
        sentences.append(
            f"Доля автомобилей, успевших к дедлайну: {row.baseline:.1f} % в базовом "
            f"сценарии и {row.mas:.1f} % в мультиагентном."
        )
    if "avg_price_rub_per_kwh" in by_key:
        row = by_key["avg_price_rub_per_kwh"]
        sentences.append(
            f"Средняя цена для водителей: {row.baseline:.2f} → {row.mas:.2f} руб/кВт·ч."
        )
    return sentences