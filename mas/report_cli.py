"""Отчёт из командной строки.

Пример: python -m mas.report_cli scenarios/evening_peak.json --seeds 5 --html runs/report.html --csv runs/report.csv
"""

import argparse
from pathlib import Path

from mas.cli import DEFAULT_MODELS_PATH, apply_overrides
from mas.engine import DEFAULT_WARMUP_DAYS
from mas.ev_models import load_ev_models
from mas.export import report_csv, report_html
from mas.multiseed import run_seeds
from mas.report import conclusions, report_rows
from mas.scenario import load_scenario


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Отчёт: мультиагентная система против базового сценария на нескольких seed"
    )
    parser.add_argument("scenario", help="путь к JSON-файлу сценария")
    parser.add_argument("--seeds", type=int, default=3,
                        help="число прогонов: seed подряд, начиная с seed сценария")
    parser.add_argument("--days", type=int, help="число суток вместо указанного в сценарии")
    parser.add_argument("--warmup-days", type=int, default=DEFAULT_WARMUP_DAYS,
                        help="суток истории до начала прогона")
    parser.add_argument("--models", default=str(DEFAULT_MODELS_PATH),
                        help="JSON-файл с моделями автомобилей")
    parser.add_argument("--csv", dest="csv_path", help="сохранить таблицу в CSV")
    parser.add_argument("--html", dest="html_path", help="сохранить таблицу в HTML")
    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    if args.seeds < 1:
        print("Число прогонов должно быть не меньше 1")
        return 2
    config = apply_overrides(load_scenario(Path(args.scenario)), days=args.days)
    seeds = tuple(range(config.seed, config.seed + args.seeds))
    result = run_seeds(
        config, load_ev_models(Path(args.models)), seeds, warmup_days=args.warmup_days
    )
    rows = report_rows(result)
    title = f"Отчёт: {result.scenario}, {result.days} сут., seed {seeds[0]}–{seeds[-1]}"
    print(title)
    for row in rows:
        print(f"{row.label:<48} {row.baseline_text:>10} {row.mas_text:>10}  {row.change_text}")
    for sentence in conclusions(rows):
        print("-", sentence)
    if args.csv_path:
        Path(args.csv_path).write_text(report_csv(rows), encoding="utf-8-sig")
    if args.html_path:
        Path(args.html_path).write_text(report_html(rows, title), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())