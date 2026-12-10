from streamlit_option_menu import option_menu
import streamlit as st

from components.ui import t, esc, initials, language_selector, PRIMARY, TEXT

PAGES = [
    ("Answer", "answer", "file-earmark-check"),
    ("Assignment", "assignment", "clipboard-data"),
    ("Information", "information", "info-circle"),
    ("Change Password", "change_password", "shield-lock"),
    ("Support", "support", "life-preserver"),
]

_MENU_STYLES = {
    "container": {"padding": "0", "background-color": "transparent"},
    "icon": {"font-size": "16px", "color": "#64748B"},
    "nav-link": {
        "font-size": "14px",
        "font-weight": "500",
        "color": TEXT,
        "text-align": "left",
        "margin": "2px 0",
        "padding": "9px 12px",
        "border-radius": "10px",
        "--hover-color": "#F1F5F9",
    },
    "nav-link-selected": {
        "background-color": "#EFF6FF",
        "color": PRIMARY,
        "font-weight": "600",
    },
}


def render_sidebar() -> str:
    """Render the sidebar and return the selected page key (e.g. "Answer")."""
    current = st.session_state.get("current_page", "Answer")
    keys = [p[0] for p in PAGES]
    default_index = keys.index(current) if current in keys else 0

    with st.sidebar:
        st.markdown(
            f"""<div class="mcr-brand">
                    <div class="mcr-brand__logo">MC</div>
                    <div>
                        <div class="mcr-brand__name">{esc(t('app_name'))}</div>
                        <div class="mcr-brand__tag">{esc(t('app_tagline'))}</div>
                    </div>
                </div>""",
            unsafe_allow_html=True,
        )

        name = st.session_state.get("user_name") or ""
        email = st.session_state.get("user_email") or ""
        if name or email:
            st.markdown(
                f"""<div class="mcr-user">
                        <div class="mcr-user__avatar">{esc(initials(name or email))}</div>
                        <div>
                            <div class="mcr-user__name">{esc(name or email)}</div>
                            <div class="mcr-user__mail">{esc(email if name else '')}</div>
                        </div>
                    </div>""",
                unsafe_allow_html=True,
            )

        st.markdown(f"<div class='mcr-side-label'>{esc(t('menu'))}</div>", unsafe_allow_html=True)
        labels = [t(p[1]) for p in PAGES]
        selected_label = option_menu(
            menu_title=None,
            options=labels,
            icons=[p[2] for p in PAGES],
            default_index=default_index,
            styles=_MENU_STYLES,
        )
        selected = keys[labels.index(selected_label)] if selected_label in labels else keys[default_index]
        st.session_state["current_page"] = selected

        st.markdown(f"<div class='mcr-side-label'>{esc(t('language'))}</div>", unsafe_allow_html=True)
        language_selector("lang_sidebar")

        st.markdown("<div style='height:.6rem'></div>", unsafe_allow_html=True)
        if st.button(t("logout"), icon=":material/logout:", use_container_width=True):
            from auth.streamlit_javascript import delete_jwt
            delete_jwt()

    return selected
