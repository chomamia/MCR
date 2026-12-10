import streamlit as st
from components.ui import t, esc, page_header, section_title, ICONS

SAMPLE_DATA_URL = "https://drive.google.com/drive/u/0/folders/1alfrgJfDU5pPmyfQebIzMv7G0tcARu8k"


def _as_list(value):
    return value if isinstance(value, list) else [value]


def show():
    """About the application, key features and a step-by-step guide."""
    page_header(t("application_info"), t("info_subtitle"), icon=ICONS["info"])

    with st.container(border=True, key="card_about"):
        section_title(t("about_title"))
        st.markdown(f"<p class='mcr-muted'>{esc(t('about_desc'))}</p>", unsafe_allow_html=True)

    left, right = st.columns([1, 1.25], gap="medium")
    with left:
        with st.container(border=True, key="card_features"):
            section_title(t("features_title"))
            items = "".join(f"<li>{esc(item)}</li>" for item in _as_list(t("features")))
            st.markdown(f"<ul class='mcr-list'>{items}</ul>", unsafe_allow_html=True)
    with right:
        with st.container(border=True, key="card_guide"):
            section_title(t("guide_title"))
            steps = "".join(f"<li>{esc(step)}</li>" for step in _as_list(t("guide_steps")))
            st.markdown(f"<ol class='mcr-steps'>{steps}</ol>", unsafe_allow_html=True)
            st.link_button(t("download_sample"), SAMPLE_DATA_URL, icon=":material/download:")
