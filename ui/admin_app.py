"""Интерфейс администратора: симуляция и прежняя панель сети."""

import streamlit as st

from ui.helpers import clear_session
from ui.legacy.admin_panel import render_admin_interface
from ui.simulation_page import render_simulation_page
from ui.navigation import SECTION_NETWORK, SECTION_SIMULATION, choose_admin_section
from ui.report_page import render_report_page


def render_admin_app() -> None:
    section = choose_admin_section()
    st.divider()
    if section == SECTION_NETWORK:
        render_admin_interface()
        return
    if st.button("Выйти", key="sim_logout"):
        clear_session()
        st.rerun()
    if section == SECTION_SIMULATION:
        render_simulation_page()
    else:
        render_report_page()