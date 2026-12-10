import pandas as pd
import streamlit as st
from components.upload_section import render_upload_answer_section
from components.table_section import render_table_section_answer
from components.ui import t, page_header, stat_cards, ICONS
from database.answer import get_all_answers


def _nunique(df, column):
    return int(df[column].nunique()) if column in df.columns else 0


def show():
    """Answer-key management: upload .xlsx answer keys and browse existing ones."""
    page_header(t("answer_management"), t("answer_subtitle"), icon=ICONS["answer"])

    stats_slot = st.empty()

    with st.container(border=True, key="card_upload_answer"):
        render_upload_answer_section()

    # Read after the upload section so freshly uploaded keys show up immediately.
    df = get_all_answers(st.session_state["id"])

    total_questions = 0
    if "Number Of Answers" in df.columns and not df.empty:
        total_questions = int(pd.to_numeric(df["Number Of Answers"], errors="coerce").fillna(0).sum())
    with stats_slot.container():
        stat_cards([
            (t("stat_answer_keys"), len(df), "", "accent"),
            (t("stat_courses"), _nunique(df, "Course ID")),
            (t("stat_test_forms"), _nunique(df, "Test Form Code")),
            (t("stat_total_questions"), total_questions),
        ])

    with st.container(border=True, key="card_table_answer"):
        render_table_section_answer(df)
