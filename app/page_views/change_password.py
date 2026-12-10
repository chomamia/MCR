import streamlit as st
from database.user import update_password
from components.ui import t, page_header, section_title, ICONS


def show():
    """Change the signed-in user's password; signs the user out on success."""
    page_header(t("change_password"), t("change_password_subtitle"), icon=ICONS["lock"])

    col, _ = st.columns([1.1, 1])
    with col:
        with st.container(border=True, key="card_password"):
            section_title(t("security_title"), description=t("password_hint"))
            with st.form("change_password_form", border=False):
                old_password = st.text_input(t("old_password"), type="password")
                new_password = st.text_input(t("new_password"), type="password")
                confirm_password = st.text_input(t("confirm_new_password"), type="password")
                submitted = st.form_submit_button(
                    t("update_password"), type="primary", icon=":material/lock_reset:", use_container_width=True
                )

            if submitted:
                if not old_password or not new_password or not confirm_password:
                    st.error(t("fill_all_fields"))
                elif new_password != confirm_password:
                    st.error(t("password_not_match"))
                elif new_password == old_password:
                    st.error(t("password_same_as_old"))
                elif update_password(st.session_state.get("id"), old_password, new_password):
                    # Shown on the login screen after the forced sign-out.
                    st.session_state["auth_flash"] = t("password_updated_success")
                    from auth.streamlit_javascript import delete_jwt
                    delete_jwt()
                else:
                    st.error(t("password_update_failed"))
