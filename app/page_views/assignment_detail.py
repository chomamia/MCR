import pandas as pd
import streamlit as st
from components.table_section import render_table_section
from components.ui import t, page_header, stat_cards, section_title, format_score, ICONS, SUCCESS, DANGER
from database.assignment import get_assignments_by_id, get_all_assignments
from page_views.answer_detail import back_button


def _student_name(meta) -> str:
    parts = [meta.get("Last Name"), meta.get("Middle Name"), meta.get("First Name")]
    name = " ".join(str(p).strip() for p in parts if p and str(p).strip() and str(p) != "nan")
    return name or str(meta.get("Student ID") or "—")


def show(id: str):
    """Detail view of one graded answer sheet."""
    user_id = st.session_state["id"]
    back_button("Assignment")

    sheets = get_all_assignments(user_id)
    match = sheets[sheets["ID"] == id] if "ID" in sheets.columns else sheets.iloc[0:0]
    if match.empty:
        page_header(t("not_found_title"), t("not_found_desc"), icon=ICONS["assignment"],
                    breadcrumb=[t("assignment_management"), id])
        return
    meta = match.iloc[0]
    name = _student_name(meta)

    page_header(
        name,
        t("assignment_detail_subtitle"),
        icon=ICONS["assignment"],
        breadcrumb=[t("assignment_management"), name],
    )

    try:
        df = get_assignments_by_id(user_id, id)
    except Exception:
        st.error(t("err_detail_no_key"), icon=":material/error:")
        return

    total = len(df)
    correct = int(df["Corect"].sum()) if "Corect" in df.columns else 0
    stat_cards([
        (t("stat_score"), format_score(meta.get("Score")), t("out_of_10"), "success"),
        (t("stat_correct"), f"{correct}/{total}", t("stat_wrong_n", n=total - correct), "accent"),
        (t("stat_student_id"), meta.get("Student ID", "—")),
        (t("stat_course_form"), f"{meta.get('Course ID', '—')} · {meta.get('Test Form Code', '—')}"),
    ])

    with st.container(border=True, key="card_assignment_detail"):
        section_title(t("graded_answers"), right=t("records_count", n=total))
        if df.empty:
            st.info(t("empty_assignment_detail"), icon=":material/inbox:")
            return

        ok_label, ko_label = f"✓ {t('correct')}", f"✗ {t('wrong')}"
        table = pd.DataFrame({
            t("col_question"): df["Question"],
            t("col_student_answer"): df["Answer"],
            t("col_correct_answer"): df["Correct Answer"],
            t("col_result"): df["Corect"].map(lambda ok: ok_label if ok else ko_label),
            t("col_score"): pd.to_numeric(df["Score"], errors="coerce").round(2),
        })
        result_col = t("col_result")

        def _row_style(row):
            wrong = row[result_col] == ko_label
            base = "background-color: #FEF2F2" if wrong else ""
            return [
                f"{base}; color: {DANGER if wrong else SUCCESS}; font-weight: 600" if col == result_col else base
                for col in row.index
            ]

        styled = table.style.apply(_row_style, axis=1).format({t("col_score"): "{:.2f}"})
        render_table_section(styled, height=min(620, 38 + 35 * max(total, 1)))
