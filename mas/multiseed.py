"""Прогон сценария на нескольких seed с усреднением показателей."""

from collections.abc import Callable
from dataclasses import dataclass, replace
from statistics import mean, stdev

from mas.comparison import METRICS, Comparison, ComparisonRow, MetricSpec, run_comparison
from mas.engine import DEFAULT_WARMUP_DAYS
from mas.scenario import ScenarioConfig


@dataclass(frozen=True)
class SeedAverages:
    """Средние показатели по нескольким seed и их стандартные отклонения."""

    scenario: str
    days: int
    seeds: tuple[int, ...]
    baseline_mean: dict[str, float]
    mas_mean: dict[str, float]
    baseline_std: dict[str, float]
    mas_std: dict[str, float]

    def rows(self) -> list[ComparisonRow]:
        """Строки сравнения по средним значениям: подходят для report_rows."""
        return [
            ComparisonRow(spec, self.baseline_mean[spec.key], self.mas_mean[spec.key])
            for spec in METRICS
        ]

    def spread_text(self, spec: MetricSpec) -> tuple[str, str]:
        """Стандартные отклонения (базовый, мультиагентная) в единицах показателя."""
        scale = 100.0 if spec.unit == "%" else 1.0
        return (
            f"{self.baseline_std[spec.key] * scale:.{spec.decimals}f}",
            f"{self.mas_std[spec.key] * scale:.{spec.decimals}f}",
        )


def _spread(values: list[float]) -> float:
    return stdev(values) if len(values) > 1 else 0.0


def average(comparisons: list[Comparison]) -> SeedAverages:
    """Среднее и разброс каждого показателя по списку прогонов."""
    if not comparisons:
        raise ValueError("Нет прогонов для усреднения")
    series = {spec.key: ([], []) for spec in METRICS}
    for comparison in comparisons:
        for row in comparison.rows():
            series[row.spec.key][0].append(row.baseline)
            series[row.spec.key][1].append(row.mas)
    first = comparisons[0]
    return SeedAverages(
        scenario=first.scenario,
        days=first.days,
        seeds=tuple(comparison.seed for comparison in comparisons),
        baseline_mean={key: mean(base) for key, (base, _) in series.items()},
        mas_mean={key: mean(mas) for key, (_, mas) in series.items()},
        baseline_std={key: _spread(base) for key, (base, _) in series.items()},
        mas_std={key: _spread(mas) for key, (_, mas) in series.items()},
    )


def run_seeds(
    config: ScenarioConfig,
    models,
    seeds,
    warmup_days: int = DEFAULT_WARMUP_DAYS,
    progress: Callable[[float, str], None] | None = None,
) -> SeedAverages:
    """Запускает сравнение на каждом seed; progress(доля, подпись) вызывается после каждого."""
    seeds = tuple(seeds)
    if not seeds:
        raise ValueError("Не заданы seed")
    comparisons = []
    for index, seed in enumerate(seeds, start=1):
        comparison, _, _ = run_comparison(replace(config, seed=seed), models, warmup_days)
        comparisons.append(comparison)
        if progress:
            progress(index / len(seeds), f"seed {seed}")
    return average(comparisons)