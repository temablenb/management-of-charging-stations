"""Страница «Отчёт»: усреднение по нескольким seed, выводы и выгрузка."""

import pandas as pd
import streamlit as st

from mas.cli import DEFAULT_MODELS_PATH, apply_overrides
from mas.comparison import METRICS
from mas.ev_models import load_ev_models
from mas.export import report_csv, report_html
from mas.multiseed import SeedAverages, run_seeds
from mas.report import conclusions, report_rows
from ui.charts import comparison_figure
from ui.scenarios import available_scenarios, load_by_name

REPORT_KEY = "report_result"


def render_report_page() -> None:
    st.subheader("Отчёт: мультиагентная система против базового сценария")
    names = list(available_scenarios())
    name = st.selectbox(
        "Сценарий", names,
        index=names.index("default") if "default" in names else 0, key="report_scenario",
    )
    base = load_by_name(name)
    col1, col2, col3 = st.columns(3)
    count = col1.number_input("Число прогонов (seed)", min_value=1, max_value=10, value=3, step=1, key="report_count")
    first_seed = col2.number_input("Начальный seed", min_value=0, value=int(base.seed), step=1, key=f"report_seed_{name}")
    days = col3.number_input("Суток", min_value=1, max_value=14, value=int(base.days), step=1, key=f"report_days_{name}")
    seeds = tuple(range(int(first_seed), int(first_seed) + int(count)))
    if st.button("Построить отчёт", type="primary", key="report_run"):
        bar = st.progress(0.0, text="Подготовка…")
        st.session_state[REPORT_KEY] = run_seeds(
            apply_overrides(base, days=int(days)),
            load_ev_models(DEFAULT_MODELS_PATH),
            seeds,
            progress=lambda share, label: bar.progress(min(share, 1.0), text=f"Готово: {label}"),
        )
        bar.empty()
    result = st.session_state.get(REPORT_KEY)
    if result is not None:
        render_report(result)


def render_report(result: SeedAverages) -> None:
    rows = report_rows(result)
    title = f"Отчёт: {result.scenario}, {result.days} сут., seed {', '.join(map(str, result.seeds))}"
    note = f"Средние значения по {len(result.seeds)} прогонам"
    st.divider()
    st.subheader(title)
    st.caption(note)
    st.dataframe(
        pd.DataFrame([
            {"Показатель": row.label, "Ед.": row.unit, "Базовый": row.baseline_text,
             "Мультиагентная": row.mas_text, "Изменение": row.change_text}
            for row in rows
        ]),
        hide_index=True, use_container_width=True,
    )
    chart = comparison_figure(rows)
    st.plotly_chart(chart, use_container_width=True)
    st.markdown("**Выводы**")
    for sentence in conclusions(rows):
        st.markdown(f"- {sentence}")
    with st.expander("Разброс по seed (стандартное отклонение)"):
        st.dataframe(
            pd.DataFrame([
                dict(zip(("Показатель", "σ базового", "σ мультиагентной"),
                         (row.label, *result.spread_text(spec))))
                for row, spec in zip(rows, METRICS)
            ]),
            hide_index=True, use_container_width=True,
        )
    col_csv, col_html = st.columns(2)
    col_csv.download_button(
        "Скачать CSV", report_csv(rows).encode("utf-8-sig"),
        file_name=f"report_{result.scenario}.csv", mime="text/csv", key="report_csv",
    )
    chart_html = chart.to_html(full_html=False, include_plotlyjs="cdn")
    col_html.download_button(
        "Скачать HTML", report_html(rows, title, note, chart_html).encode("utf-8"),
        file_name=f"report_{result.scenario}.html", mime="text/html", key="report_html",
    )