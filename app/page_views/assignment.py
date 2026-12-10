import pandas as pd
import streamlit as st
from components.upload_section import render_upload_assignment_section
from components.table_section import render_table_section_assignment
from components.ui import t, page_header, stat_cards, format_score, ICONS
from database.assignment import get_all_assignments

PASS_SCORE = 5.0


def show():
    """Answer-sheet management: upload scanned sheets, auto-grade, browse and export results."""
    page_header(t("assignment_management"), t("assignment_subtitle"), icon=ICONS["assignment"])

    stats_slot = st.empty()

    with st.container(border=True, key="card_upload_assignment"):
        render_upload_assignment_section()

    # Read after the upload section so freshly graded sheets show up immediately.
    df = get_all_assignments(st.session_state["id"])
    if "Score" in df.columns:
        df["Score"] = pd.to_numeric(df["Score"], errors="coerce").round(2)

    scores = df["Score"].dropna() if "Score" in df.columns else pd.Series(dtype=float)
    has_scores = not scores.empty
    pass_rate = f"{(scores >= PASS_SCORE).mean() * 100:.0f}%" if has_scores else "—"
    with stats_slot.container():
        stat_cards([
            (t("stat_sheets"), len(df), "", "accent"),
            (t("stat_avg_score"), format_score(scores.mean()) if has_scores else "—", t("out_of_10")),
            (t("stat_max_score"), format_score(scores.max()) if has_scores else "—", t("out_of_10"), "success"),
            (t("stat_pass_rate"), pass_rate, t("pass_rule", score=int(PASS_SCORE))),
        ])

    with st.container(border=True, key="card_table_assignment"):
        render_table_section_assignment(df)
