"""Shared look & feel: global CSS, page headers, stat cards and small helpers."""
import html
from typing import Iterable, Optional, Sequence, Tuple

import streamlit as st

from utils import get_localized_string

PRIMARY = "#2563EB"
PRIMARY_DARK = "#1D4ED8"
TEXT = "#0F172A"
MUTED = "#64748B"
BORDER = "#E2E8F0"
SUCCESS = "#16A34A"
DANGER = "#DC2626"


_SVG = ('<svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" viewBox="0 0 24 24" fill="none" '
        'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{}</svg>')

ICONS = {
    "answer": _SVG.format('<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/>'
                          '<path d="M14 2v4a2 2 0 0 0 2 2h4"/><path d="m9 15 2 2 4-4"/>'),
    "assignment": _SVG.format('<rect width="8" height="4" x="8" y="2" rx="1"/>'
                              '<path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"/>'
                              '<path d="M12 11h4"/><path d="M12 16h4"/><path d="M8 11h.01"/><path d="M8 16h.01"/>'),
    "info": _SVG.format('<circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/>'),
    "lock": _SVG.format('<rect width="18" height="11" x="3" y="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>'),
    "support": _SVG.format('<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="4"/>'
                           '<path d="m4.93 4.93 4.24 4.24"/><path d="m14.83 9.17 4.24-4.24"/>'
                           '<path d="m14.83 14.83 4.24 4.24"/><path d="m9.17 14.83-4.24 4.24"/>'),
}


def t(key: str, **kwargs) -> str:
    """Localized string for the current session language, with optional formatting."""
    value = get_localized_string(key, st.session_state.get("lang", "en"))
    if kwargs and isinstance(value, str):
        try:
            return value.format(**kwargs)
        except (KeyError, IndexError):
            return value
    return value


def esc(value) -> str:
    return html.escape("" if value is None else str(value))


_GLOBAL_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

html, body, [class*="css"], .stApp, .stMarkdown, button, input, textarea, select {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
}

/* ---- Chrome ---------------------------------------------------------- */
#MainMenu, footer, [data-testid="stAppDeployButton"], [data-testid="stDecoration"] { display: none !important; }
[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 2.2rem; padding-bottom: 3rem; max-width: 1400px; }

/* ---- Sidebar --------------------------------------------------------- */
[data-testid="stSidebar"] { border-right: 1px solid #E2E8F0; }
[data-testid="stSidebar"] .block-container,
[data-testid="stSidebarUserContent"] { padding-top: 1.2rem; }
.mcr-brand { display: flex; align-items: center; gap: .75rem; padding: .25rem .25rem 1rem; }
.mcr-brand__logo {
    width: 40px; height: 40px; border-radius: 10px; flex: 0 0 40px;
    background: linear-gradient(135deg, #2563EB 0%, #4F46E5 100%);
    display: grid; place-items: center; color: #fff; font-weight: 700; font-size: 15px;
    box-shadow: 0 6px 14px rgba(37, 99, 235, .28);
}
.mcr-brand__name { font-weight: 700; font-size: .95rem; color: #0F172A; line-height: 1.15; }
.mcr-brand__tag { font-size: .78rem; color: #64748B; }
.mcr-user {
    display: flex; align-items: center; gap: .65rem; padding: .7rem .75rem;
    border: 1px solid #E2E8F0; border-radius: 12px; background: #F8FAFC; margin-bottom: .9rem;
}
.mcr-user__avatar {
    width: 34px; height: 34px; border-radius: 50%; flex: 0 0 34px;
    background: #DBEAFE; color: #1D4ED8; display: grid; place-items: center;
    font-weight: 600; font-size: 13px;
}
.mcr-user__name { font-weight: 600; font-size: .88rem; color: #0F172A; line-height: 1.2;
    white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 170px; }
.mcr-user__mail { font-size: .75rem; color: #64748B;
    white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 170px; }
.mcr-side-label { font-size: .7rem; font-weight: 600; letter-spacing: .06em; text-transform: uppercase;
    color: #94A3B8; margin: 1.1rem 0 .35rem .2rem; }

/* ---- Page header ----------------------------------------------------- */
.mcr-header { display: flex; align-items: center; gap: 1rem; margin-bottom: 1.4rem; }
.mcr-header__icon {
    width: 48px; height: 48px; border-radius: 12px; flex: 0 0 48px;
    background: #EFF6FF; color: #2563EB; display: grid; place-items: center; font-size: 22px;
    border: 1px solid #DBEAFE;
}
.mcr-crumb { font-size: .8rem; color: #64748B; margin-bottom: .1rem; }
.mcr-crumb b { color: #334155; font-weight: 600; }
.mcr-header h1 { font-size: 1.55rem !important; font-weight: 700 !important; color: #0F172A;
    margin: 0 !important; padding: 0 !important; line-height: 1.25 !important; }
.mcr-header p { margin: .15rem 0 0; color: #64748B; font-size: .92rem; }

/* ---- Stat cards ------------------------------------------------------ */
.mcr-stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 1rem; margin-bottom: 1.1rem; }
.mcr-stat {
    background: #fff; border: 1px solid #E2E8F0; border-radius: 14px; padding: 1rem 1.15rem;
    box-shadow: 0 1px 2px rgba(15, 23, 42, .04);
}
.mcr-stat__label { font-size: .8rem; color: #64748B; font-weight: 500; }
.mcr-stat__value { font-size: 1.6rem; font-weight: 700; color: #0F172A; margin-top: .2rem; line-height: 1.2; }
.mcr-stat__hint { font-size: .75rem; color: #94A3B8; margin-top: .15rem; }
.mcr-stat--accent { border-left: 4px solid #2563EB; }
.mcr-stat--success { border-left: 4px solid #16A34A; }
.mcr-stat--warn { border-left: 4px solid #F59E0B; }

/* ---- Cards (st.container(border=True, key="card_*")) ----------------- */
[class*="st-key-card"] {
    background: #FFFFFF; border: 1px solid #E2E8F0 !important; border-radius: 14px !important;
    box-shadow: 0 1px 2px rgba(15, 23, 42, .04); padding: 1.1rem 1.25rem 1.2rem !important;
}
.mcr-section { display: flex; align-items: baseline; justify-content: space-between; gap: 1rem; }
.mcr-section h3 { font-size: 1.02rem !important; font-weight: 600 !important; margin: 0 !important; padding: 0 !important; color: #0F172A; }
.mcr-section span { font-size: .8rem; color: #64748B; }
.mcr-section-desc { font-size: .84rem; color: #64748B; margin: .2rem 0 .6rem; }
.mcr-pill { display: inline-block; padding: .12rem .55rem; border-radius: 999px; font-size: .75rem;
    font-weight: 600; background: #EFF6FF; color: #1D4ED8; border: 1px solid #DBEAFE; }

/* ---- Widgets --------------------------------------------------------- */
.stButton > button, .stDownloadButton > button, .stFormSubmitButton > button {
    border-radius: 10px; font-weight: 600; min-height: 2.5rem; transition: all .15s ease;
}
[data-testid="stFileUploaderDropzone"] {
    border: 1.5px dashed #CBD5E1; background: #F8FAFC; border-radius: 12px;
}
[data-testid="stFileUploaderDropzone"]:hover { border-color: #2563EB; background: #EFF6FF; }
[data-testid="stAlert"] { border-radius: 10px; }
[data-testid="stDataFrame"] { border: 1px solid #E2E8F0; border-radius: 12px; overflow: hidden; }
hr { margin: .6rem 0 1rem !important; }

/* ---- Info / prose ---------------------------------------------------- */
.mcr-list { margin: .3rem 0 0; padding-left: 0; list-style: none; }
.mcr-list li { position: relative; padding: .38rem 0 .38rem 1.7rem; color: #334155; font-size: .93rem; }
.mcr-list li::before { content: "✓"; position: absolute; left: 0; top: .36rem; width: 1.15rem; height: 1.15rem;
    border-radius: 50%; background: #DCFCE7; color: #16A34A; font-size: .7rem; font-weight: 700;
    display: grid; place-items: center; }
.mcr-steps { counter-reset: step; margin: .3rem 0 0; padding: 0; list-style: none; }
.mcr-steps li { counter-increment: step; position: relative; padding: .45rem 0 .45rem 2.3rem; color: #334155; font-size: .93rem; }
.mcr-steps li::before { content: counter(step); position: absolute; left: 0; top: .4rem; width: 1.55rem; height: 1.55rem;
    border-radius: 50%; background: #EFF6FF; color: #1D4ED8; border: 1px solid #DBEAFE;
    font-size: .78rem; font-weight: 700; display: grid; place-items: center; }
.mcr-muted { color: #64748B; font-size: .9rem; }
.mcr-contact { display: flex; align-items: center; gap: 1rem; }
.mcr-contact__avatar { width: 56px; height: 56px; border-radius: 50%; background: linear-gradient(135deg, #2563EB, #4F46E5);
    color: #fff; display: grid; place-items: center; font-weight: 700; font-size: 1.1rem; flex: 0 0 56px; }
.mcr-contact__name { font-weight: 600; font-size: 1.02rem; color: #0F172A; }
.mcr-contact a { color: #2563EB; text-decoration: none; font-size: .9rem; }
.mcr-contact a:hover { text-decoration: underline; }
</style>
"""


def inject_global_css() -> None:
    st.markdown(_GLOBAL_CSS, unsafe_allow_html=True)


def initials(name: str) -> str:
    parts = [p for p in (name or "").replace("@", " ").split() if p]
    if not parts:
        return "U"
    if len(parts) == 1:
        return parts[0][:2].upper()
    return (parts[0][0] + parts[-1][0]).upper()


def page_header(title: str, subtitle: Optional[str] = None, icon: str = "📄",
                breadcrumb: Optional[Sequence[str]] = None) -> None:
    crumb = ""
    if breadcrumb:
        items = [esc(b) for b in breadcrumb]
        crumb = "<div class='mcr-crumb'>" + " &nbsp;/&nbsp; ".join(items[:-1] + [f"<b>{items[-1]}</b>"]) + "</div>"
    sub = f"<p>{esc(subtitle)}</p>" if subtitle else ""
    st.markdown(
        f"""<div class="mcr-header">
                <div class="mcr-header__icon">{icon}</div>
                <div>{crumb}<h1>{esc(title)}</h1>{sub}</div>
            </div>""",
        unsafe_allow_html=True,
    )


def stat_cards(items: Iterable[Tuple]) -> None:
    """items: (label, value[, hint[, variant]]) where variant is accent|success|warn."""
    cards = []
    for item in items:
        label, value = item[0], item[1]
        hint = item[2] if len(item) > 2 else ""
        variant = item[3] if len(item) > 3 else ""
        cls = f"mcr-stat mcr-stat--{variant}" if variant else "mcr-stat"
        hint_html = f"<div class='mcr-stat__hint'>{esc(hint)}</div>" if hint else ""
        cards.append(
            f"<div class='{cls}'><div class='mcr-stat__label'>{esc(label)}</div>"
            f"<div class='mcr-stat__value'>{esc(value)}</div>{hint_html}</div>"
        )
    st.markdown(f"<div class='mcr-stats'>{''.join(cards)}</div>", unsafe_allow_html=True)


def section_title(title: str, right: str = "", description: str = "") -> None:
    right_html = f"<span>{esc(right)}</span>" if right else ""
    desc_html = f"<div class='mcr-section-desc'>{esc(description)}</div>" if description else ""
    st.markdown(
        f"<div class='mcr-section'><h3>{esc(title)}</h3>{right_html}</div>{desc_html}",
        unsafe_allow_html=True,
    )


def _on_language_change(key: str) -> None:
    choice = st.session_state.get(key)
    if choice:
        st.session_state["lang"] = choice
    else:  # clicking the active option deselects it: keep the current language selected
        st.session_state[key] = st.session_state.get("lang", "en")


def language_selector(key: str) -> None:
    """Compact English / Tiếng Việt switch bound to st.session_state['lang']."""
    st.segmented_control(
        t("language"),
        options=["en", "vi"],
        default=st.session_state.get("lang", "en"),
        format_func=lambda x: "English" if x == "en" else "Tiếng Việt",
        key=key,
        on_change=_on_language_change,
        args=(key,),
        label_visibility="collapsed",
    )


def format_score(value) -> str:
    try:
        return f"{float(value):.2f}"
    except (TypeError, ValueError):
        return "—"
