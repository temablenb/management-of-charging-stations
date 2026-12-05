from pathlib import Path

from mas.report_cli import main

SCENARIO = Path(__file__).resolve().parent.parent / "scenarios" / "default.json"
SMALL = ["--days", "1", "--seeds", "2", "--warmup-days", "1"]


def test_main_prints_report(capsys):
    assert main([str(SCENARIO)] + SMALL) == 0
    output = capsys.readouterr().out
    assert "Отчёт:" in output and "Тактов с превышением лимита" in output


def test_main_writes_csv_and_html(tmp_path):
    csv_path, html_path = tmp_path / "report.csv", tmp_path / "report.html"
    main([str(SCENARIO)] + SMALL + ["--csv", str(csv_path), "--html", str(html_path)])
    assert csv_path.read_text(encoding="utf-8-sig").startswith("Показатель;")
    assert "<table>" in html_path.read_text(encoding="utf-8")


def test_main_rejects_zero_seeds():
    assert main([str(SCENARIO), "--seeds", "0"]) == 2