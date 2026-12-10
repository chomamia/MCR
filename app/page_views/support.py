import streamlit as st
from components.ui import t, esc, initials, page_header, section_title, ICONS

AUTHOR_NAME = "Trịnh Duy Nguyên"
AUTHOR_EMAIL = "trinhduynguyen123@gmail.com"


def show():
    """Support / contact page."""
    page_header(t("support"), t("support_subtitle"), icon=ICONS["support"])

    col, _ = st.columns([1.2, 1])
    with col:
        with st.container(border=True, key="card_support"):
            section_title(t("contact_title"), description=t("contact_author"))
            st.markdown(
                f"""<div class="mcr-contact">
                        <div class="mcr-contact__avatar">{esc(initials(AUTHOR_NAME))}</div>
                        <div>
                            <div class="mcr-contact__name">{esc(AUTHOR_NAME)}</div>
                            <div class="mcr-muted">{esc(t('author_role'))}</div>
                            <a href="mailto:{esc(AUTHOR_EMAIL)}">{esc(AUTHOR_EMAIL)}</a>
                        </div>
                    </div>""",
                unsafe_allow_html=True,
            )
            st.markdown("<div style='height:.8rem'></div>", unsafe_allow_html=True)
            st.link_button(t("send_email"), f"mailto:{AUTHOR_EMAIL}", icon=":material/mail:", type="primary")
