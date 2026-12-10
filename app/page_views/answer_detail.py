import streamlit as st
from components.table_section import render_table_section
from components.ui import t, page_header, stat_cards, section_title, ICONS
from database.answer import get_answer_by_id, get_all_answers


def back_button(parent: str) -> None:
    if st.button(t("back"), icon=":material/arrow_back:", type="tertiary", key=f"back_{parent}"):
        st.query_params.clear()
        st.query_params["page"] = parent
        st.session_state["current_page"] = parent
        st.rerun()


def show(id: str):
    """Detail view of one answer key."""
    user_id = st.session_state["id"]
    back_button("Answer")

    answers = get_all_answers(user_id)
    match = answers[answers["ID"] == id] if "ID" in answers.columns else answers.iloc[0:0]
    if match.empty:
        page_header(t("not_found_title"), t("not_found_desc"), icon=ICONS["answer"],
                    breadcrumb=[t("answer_management"), id])
        return
    meta = match.iloc[0]

    page_header(
        meta.get("File Name") or id,
        t("answer_detail_subtitle"),
        icon=ICONS["answer"],
        breadcrumb=[t("answer_management"), meta.get("File Name") or id],
    )

    df = get_answer_by_id(id, user_id)
    stat_cards([
        (t("stat_course"), meta.get("Course ID", "—"), "", "accent"),
        (t("stat_test_form"), meta.get("Test Form Code", "—")),
        (t("stat_questions"), len(df)),
        (t("stat_created"), str(meta.get("Create Date", "—"))[:16]),
    ])

    with st.container(border=True, key="card_answer_detail"):
        section_title(t("answer_key_table"), right=t("records_count", n=len(df)))
        table = df[["Question", "Answer"]] if {"Question", "Answer"} <= set(df.columns) else df
        render_table_section(
            table.rename(columns={"Question": t("col_question"), "Answer": t("col_correct_answer")}),
            height=min(560, 38 + 35 * max(len(table), 1)),
        )
