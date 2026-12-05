#!/usr/bin/env bash
# Проверка на чистой машине: сборка образа, симуляция и отчёт в контейнере.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p runs
docker compose build
docker compose --profile cli run --rm simulation \
  python -m mas.cli scenarios/default.json --days 1 --warmup-days 1
docker compose --profile cli run --rm simulation \
  python -m mas.report_cli scenarios/default.json --days 1 --seeds 2 --warmup-days 1 \
  --html runs/report.html --csv runs/report.csv
test -s runs/report.html
test -s runs/report.csv
echo "Проверка пройдена"