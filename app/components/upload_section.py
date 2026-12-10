import streamlit as st
from mcr.process_input import process_input
from mcr.yolo_detect import yolo_process_input
from database.answer import *
from database.assignment import *
from utils import process_anskeys, convert_insert_assignment
from components.ui import t, section_title

_ICONS = {"success": ":material/check_circle:", "error": ":material/error:", "warning": ":material/warning:"}


def _show_feedback(kind: str) -> None:
    """Show the result messages of the last upload once, then forget them."""
    for level, message in st.session_state.pop(f"upload_feedback_{kind}", []):
        getattr(st, level)(message, icon=_ICONS[level])


def _finish_upload(kind: str, key_name: str, feedback: list) -> None:
    """Store messages, reset the uploader (new widget key) and rerun so files are processed only once."""
    st.session_state[f"upload_feedback_{kind}"] = feedback
    st.session_state[key_name] += 1
    st.rerun()


def render_upload_answer_section():
    """Upload one or more answer-key workbooks (.xlsx with Key / Value columns)."""
    section_title(t("upload_answer_title"), description=t("upload_answer_hint"))
    if "upload_key" not in st.session_state:
        st.session_state.upload_key = 0
    _show_feedback("answer")

    uploaded_files = st.file_uploader(
        t("upload_answer_title"),
        type="xlsx",
        accept_multiple_files=True,
        key=f"answer_uploader_{st.session_state.upload_key}",
        label_visibility="collapsed",
    )
    if not uploaded_files:
        return

    user_id = st.session_state["id"]
    feedback = []
    with st.spinner(t("processing_files")):
        for file in uploaded_files:
            try:
                course_id, test_form_code, questions = process_anskeys(file)
            except Exception as e:
                feedback.append(("error", t("err_file_invalid", name=file.name, error=e)))
                continue
            if course_id == "" or test_form_code == "":
                feedback.append(("error", t("err_answer_required", name=file.name)))
            elif check_answer_exist(user_id, course_id, test_form_code):
                feedback.append(("warning", t("err_answer_exists", name=file.name)))
            else:
                insert_answer(user_id, file.name, course_id, test_form_code, questions)
                feedback.append(("success", t("uploaded_ok", name=file.name)))
    _finish_upload("answer", "upload_key", feedback)


def render_upload_assignment_section():
    """Upload scanned answer sheets, recognise them and grade against the matching answer key."""
    section_title(t("upload_assignment_title"), description=t("upload_assignment_hint"))
    method = st.radio(
        t("detection_method"),
        ["yolo", "image"],
        format_func=lambda m: t("method_yolo") if m == "yolo" else t("method_image"),
        horizontal=True,
    )
    if "upload_assignment_key" not in st.session_state:
        st.session_state.upload_assignment_key = 0
    _show_feedback("assignment")

    uploaded_files = st.file_uploader(
        t("upload_assignment_title"),
        type=["png", "jpg", "jpeg"],
        accept_multiple_files=True,
        key=f"assignment_uploader_{st.session_state.upload_assignment_key}",
        label_visibility="collapsed",
    )
    if not uploaded_files:
        return

    user_id = st.session_state["id"]
    feedback = []
    progress = st.progress(0.0, text=t("processing_files"))
    for index, file in enumerate(uploaded_files):
        progress.progress(index / len(uploaded_files), text=t("processing_file", name=file.name))
        try:
            if method == "yolo":
                data = yolo_process_input(file.read(), file.name)
            else:
                data = process_input(file.read(), file.name)
        except Exception as e:
            feedback.append(("error", t("err_file_invalid", name=file.name, error=e)))
            continue
        if data is None:
            feedback.append(("error", t("err_unreadable", name=file.name)))
            continue

        _, _, _, test_form_code, student_id, course_id, _, _ = convert_insert_assignment(data)
        if test_form_code == "" or student_id == "" or course_id == "":
            feedback.append(("error", t("err_assignment_required", name=file.name)))
        elif check_assignment_exist(user_id, test_form_code, student_id, course_id):
            feedback.append(("warning", t("err_assignment_exists", name=file.name)))
        elif insert_assignment(user_id, data):
            feedback.append(("success", t("uploaded_ok", name=file.name)))
        else:
            feedback.append(("error", t("err_no_answer_key", name=file.name)))
    progress.empty()
    _finish_upload("assignment", "upload_assignment_key", feedback)
