from dataclasses import replace
from pathlib import Path

import pytest

from mas.cli import DEFAULT_MODELS_PATH, apply_overrides
from mas.comparison import METRICS, run_comparison
from mas.ev_models import load_ev_models
from mas.multiseed import average, run_seeds
from mas.scenario import load_scenario

SCENARIOS = Path(__file__).resolve().parent.parent / "scenarios"
MODELS = load_ev_models(DEFAULT_MODELS_PATH)
CONFIG = apply_overrides(load_scenario(SCENARIOS / "default.json"), days=1, ev_per_day=15)
SEEDS = (1, 2)


@pytest.fixture(scope="module")
def comparisons():
    return [run_comparison(replace(CONFIG, seed=seed), MODELS, warmup_days=1)[0] for seed in SEEDS]


def test_average_keeps_seeds_in_order(comparisons):
    assert average(comparisons).seeds == SEEDS


def test_means_lie_between_runs(comparisons):
    result = average(comparisons)
    for index, spec in enumerate(METRICS):
        values = [comparison.rows()[index].mas for comparison in comparisons]
        assert min(values) - 1e-9 <= result.mas_mean[spec.key] <= max(values) + 1e-9


def test_single_run_has_zero_spread(comparisons):
    result = average(comparisons[:1])
    assert all(value == 0.0 for value in result.mas_std.values())
    assert all(value == 0.0 for value in result.baseline_std.values())
    assert result.spread_text(METRICS[0]) == ("0", "0")


def test_rows_use_means(comparisons):
    result = average(comparisons)
    assert [row.mas for row in result.rows()] == [result.mas_mean[spec.key] for spec in METRICS]


def test_run_seeds_equals_average_of_separate_runs(comparisons):
    result = run_seeds(CONFIG, MODELS, SEEDS, warmup_days=1)
    assert result.mas_mean == average(comparisons).mas_mean


def test_progress_reports_each_seed():
    calls = []
    run_seeds(CONFIG, MODELS, SEEDS, warmup_days=1,
              progress=lambda share, label: calls.append((share, label)))
    assert [share for share, _ in calls] == [0.5, 1.0]
    assert calls[0][1] == "seed 1"


def test_empty_input_raises():
    with pytest.raises(ValueError):
        run_seeds(CONFIG, MODELS, ())
    with pytest.raises(ValueError):
        average([])