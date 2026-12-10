import streamlit as st
from database.user import verify_user, add_user, get_user
from auth.jwt_utils import create_token
from auth.streamlit_javascript import save_token_to_local_storage
from components.ui import t, esc, language_selector

_AUTH_CSS = """
<style>
.block-container { padding-top: 1.5rem; max-width: 1280px; }
.mcr-hero {
    position: relative; overflow: hidden; min-height: 86vh; border-radius: 22px; padding: 2.4rem 2.6rem;
    background: radial-gradient(120% 90% at 0% 0%, #3B82F6 0%, #1D4ED8 45%, #1E1B4B 100%);
    color: #fff; display: flex; flex-direction: column; justify-content: space-between; gap: 2rem;
    box-shadow: 0 20px 45px rgba(30, 64, 175, .25);
}
.mcr-hero::after {
    content: ""; position: absolute; right: -120px; top: -120px; width: 360px; height: 360px; border-radius: 50%;
    background: rgba(255, 255, 255, .07);
}
.mcr-hero__brand { display: flex; align-items: center; gap: .7rem; font-weight: 700; font-size: 1.05rem; }
.mcr-hero__logo { width: 38px; height: 38px; border-radius: 10px; background: rgba(255,255,255,.16);
    border: 1px solid rgba(255,255,255,.28); display: grid; place-items: center; font-size: 14px; }
.mcr-hero h1 { color: #fff !important; font-size: 2.15rem !important; font-weight: 700 !important;
    line-height: 1.2 !important; margin: 0 0 .8rem !important; padding: 0 !important; max-width: 520px; }
.mcr-hero p { color: rgba(255,255,255,.82); font-size: 1rem; max-width: 500px; margin: 0; }
.mcr-hero ul { list-style: none; padding: 0; margin: 1.4rem 0 0; }
.mcr-hero li { padding: .35rem 0 .35rem 1.8rem; position: relative; color: rgba(255,255,255,.92); font-size: .95rem; }
.mcr-hero li::before { content: "✓"; position: absolute; left: 0; top: .38rem; width: 1.2rem; height: 1.2rem; border-radius: 50%;
    background: rgba(255,255,255,.18); display: grid; place-items: center; font-size: .7rem; font-weight: 700; }
.mcr-sheet { background: rgba(255,255,255,.96); border-radius: 16px; padding: 1rem 1.2rem; width: fit-content;
    box-shadow: 0 14px 30px rgba(15, 23, 42, .25); color: #0F172A; }
.mcr-sheet__title { font-size: .72rem; font-weight: 600; letter-spacing: .06em; text-transform: uppercase; color: #64748B; margin-bottom: .5rem; }
.mcr-sheet__row { display: flex; align-items: center; gap: .55rem; padding: .22rem 0; font-size: .8rem; }
.mcr-sheet__num { width: 1.5rem; color: #64748B; font-weight: 600; }
.mcr-bubble { width: 22px; height: 22px; border-radius: 50%; border: 1.5px solid #CBD5E1; display: grid; place-items: center;
    font-size: .66rem; font-weight: 600; color: #94A3B8; }
.mcr-bubble--on { background: #1D4ED8; border-color: #1D4ED8; color: #fff; }
.mcr-sheet__ok { margin-left: .4rem; color: #16A34A; font-weight: 700; }
.mcr-hero__foot { font-size: .8rem; color: rgba(255,255,255,.6); }
.mcr-auth-title { font-size: 1.6rem; font-weight: 700; color: #0F172A; margin: .2rem 0 .25rem; }
.mcr-auth-sub { color: #64748B; font-size: .93rem; margin-bottom: 1.1rem; }
.mcr-auth-alt { text-align: center; color: #64748B; font-size: .86rem; margin: 1rem 0 .4rem; }
[class*="st-key-card_auth"] { padding: 2rem 2rem 1.6rem !important; box-shadow: 0 10px 30px rgba(15, 23, 42, .06); }
</style>
"""

# Decorative answer sheet: (question number, filled option index)
_SHEET = [(1, 2), (2, 0), (3, 3), (4, 1), (5, 2)]


def _hero_html() -> str:
    rows = []
    for num, filled in _SHEET:
        bubbles = "".join(
            f"<span class='mcr-bubble{' mcr-bubble--on' if i == filled else ''}'>{opt}</span>"
            for i, opt in enumerate("ABCD")
        )
        rows.append(
            f"<div class='mcr-sheet__row'><span class='mcr-sheet__num'>{num:02d}</span>{bubbles}"
            f"<span class='mcr-sheet__ok'>✓</span></div>"
        )
    features = "".join(f"<li>{esc(t(k))}</li>" for k in ("hero_feat_1", "hero_feat_2", "hero_feat_3"))
    return f"""
    <div class="mcr-hero">
        <div class="mcr-hero__brand"><div class="mcr-hero__logo">MC</div>{esc(t('app_name'))}</div>
        <div>
            <h1>{esc(t('hero_title'))}</h1>
            <p>{esc(t('hero_desc'))}</p>
            <ul>{features}</ul>
        </div>
        <div class="mcr-sheet">
            <div class="mcr-sheet__title">{esc(t('hero_sheet_title'))}</div>
            {''.join(rows)}
        </div>
        <div class="mcr-hero__foot">© 2026 {esc(t('app_name'))} · {esc(t('app_tagline'))}</div>
    </div>
    """


def login_page():
    if "show_register" not in st.session_state:
        st.session_state["show_register"] = False
    if st.query_params.get("page") == "register":
        st.session_state["show_register"] = True

    st.markdown(_AUTH_CSS, unsafe_allow_html=True)
    left, right = st.columns([1.15, 1], gap="large", vertical_alignment="center")

    with left:
        st.markdown(_hero_html(), unsafe_allow_html=True)

    with right:
        _, form_col, _ = st.columns([0.08, 1, 0.08])
        with form_col:
            _, lang_col = st.columns([1, 1])
            with lang_col:
                language_selector("lang_login")
            with st.container(border=True, key="card_auth"):
                if st.session_state["show_register"]:
                    register_page()
                else:
                    _login_form()


def _login_form():
    st.markdown(
        f"<div class='mcr-auth-title'>{esc(t('login_title'))}</div>"
        f"<div class='mcr-auth-sub'>{esc(t('login_subtitle'))}</div>",
        unsafe_allow_html=True,
    )
    flash = st.session_state.pop("auth_flash", None)
    if flash:
        st.success(flash, icon=":material/check_circle:")
    with st.form("login_form", border=False):
        email = st.text_input(t("email"), placeholder="name@example.com")
        password = st.text_input(t("password"), type="password", placeholder="••••••••")
        st.checkbox(t("remember_me"))
        submitted = st.form_submit_button(
            t("sign_in"), type="primary", icon=":material/login:", use_container_width=True
        )

    if submitted:
        if not email or not password:
            st.error(t("fill_all_fields"))
        elif verify_user(email.strip(), password):
            user = get_user(email.strip())
            token = create_token({"email": user[1], "id": user[0], "full_name": user[2]})
            save_token_to_local_storage(token)
            st.rerun()
        else:
            st.error(t("invalid_credentials"))

    st.markdown(f"<div class='mcr-auth-alt'>{esc(t('no_account'))}</div>", unsafe_allow_html=True)
    if st.button(t("create_account"), key="register_button", use_container_width=True):
        st.session_state["show_register"] = True
        st.rerun()


def register_page():
    st.markdown(
        f"<div class='mcr-auth-title'>{esc(t('register_title'))}</div>"
        f"<div class='mcr-auth-sub'>{esc(t('register_subtitle'))}</div>",
        unsafe_allow_html=True,
    )
    with st.form("register_form", border=False):
        full_name = st.text_input(t("full_name"), placeholder=t("full_name_placeholder"))
        email_reg = st.text_input(t("email"), placeholder="name@example.com", key="reg_email")
        pw1 = st.text_input(t("password"), type="password", key="reg_pw1")
        pw2 = st.text_input(t("confirm_password"), type="password", key="reg_pw2")
        register_clicked = st.form_submit_button(
            t("create_account"), type="primary", icon=":material/person_add:", use_container_width=True
        )

    if register_clicked:
        if not full_name or not email_reg or not pw1 or not pw2:
            st.error(t("fill_all_fields"))
        elif "@" not in email_reg:
            st.error(t("invalid_email"))
        elif pw1 != pw2:
            st.error(t("password_not_match"))
        elif add_user(email_reg.strip(), pw1, full_name.strip()):
            st.session_state["show_register"] = False
            st.query_params.clear()
            st.session_state["auth_flash"] = t("register_success")
            st.rerun()
        else:
            st.error(t("user_exists"))

    st.markdown(f"<div class='mcr-auth-alt'>{esc(t('have_account'))}</div>", unsafe_allow_html=True)
    if st.button(t("back_to_login"), key="back_button", use_container_width=True):
        st.session_state["show_register"] = False
        st.query_params.clear()
        st.rerun()
