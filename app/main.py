import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), "mcr"))
import streamlit as st
from page_views import answer, assignment, answer_detail, assignment_detail, login_user, information, change_password, support
from components.sidebar import render_sidebar
from components.ui import inject_global_css
from database.create_table import create_table
from auth.streamlit_javascript import get_token_from_local_storage
from auth.jwt_utils import get_token_payload

create_table()
st.set_page_config(
    page_title="Multiple Choice Reader",
    page_icon="📝",
    layout="wide",
    initial_sidebar_state="expanded",
)
inject_global_css()

params = dict(st.query_params)
page_param = params.get("page")
id = params.get("id")
token = get_token_from_local_storage()
payload = get_token_payload(token) if token else {}

# Not signed in (no token, or token invalid / expired) -> login screen.
if not payload.get("id"):
    login_user.login_page()
    st.stop()

st.session_state.pop("awaiting_token", None)
st.session_state["id"] = payload["id"]
st.session_state["user_name"] = payload.get("full_name", "")
st.session_state["user_email"] = payload.get("email", "")

DETAIL_PAGES = {
    "answer_detail": ("Answer", answer_detail.show),
    "assignment_detail": ("Assignment", assignment_detail.show),
}

if page_param in DETAIL_PAGES and id:
    # Keep the parent page highlighted in the menu while viewing a detail page.
    st.session_state["current_page"] = DETAIL_PAGES[page_param][0]

selected_page = render_sidebar()

if page_param in DETAIL_PAGES and id:
    parent, show_detail = DETAIL_PAGES[page_param]
    if selected_page == parent:
        show_detail(id)
        st.stop()
    # The user picked another menu item while on a detail page: leave the detail view.
    st.query_params.clear()

PAGE_VIEWS = {
    "Answer": answer.show,
    "Assignment": assignment.show,
    "Information": information.show,
    "Change Password": change_password.show,
    "Support": support.show,
}
PAGE_VIEWS.get(selected_page, answer.show)()
