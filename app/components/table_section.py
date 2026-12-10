import io
from typing import Callable, List, Optional

import pandas as pd
import streamlit as st
from st_aggrid import AgGrid, GridOptionsBuilder, GridUpdateMode

from database.answer import *
from database.assignment import *
from components.ui import t, section_title, PRIMARY


def render_table_section(df: pd.DataFrame, height: int = 560, column_config: Optional[dict] = None):
    """Read-only table used on detail pages."""
    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
        height=height,
        column_config=column_config,
    )


def _excel_bytes(df: pd.DataFrame, sheet_name: str) -> bytes:
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
        df.to_excel(writer, index=False, sheet_name=sheet_name)
    return output.getvalue()


def _render_data_table(
    df: pd.DataFrame,
    kind: str,
    detail_page: str,
    clickable_columns: List[str],
    delete_fn: Callable[[List[str]], None],
    empty_message: str,
    export_name: Optional[str] = None,
):
    mode_key = f"delete_mode_{kind}"
    selection_key = f"selected_rows_{kind}"
    st.session_state.setdefault(mode_key, False)
    delete_mode = st.session_state[mode_key] and not df.empty

    # ---- Toolbar ---------------------------------------------------------
    title_col, actions_col = st.columns([3, 2], vertical_alignment="center")
    with title_col:
        section_title(t("records"), right=t("records_count", n=len(df)))
    with actions_col:
        if delete_mode:
            _, cancel_col, confirm_col = st.columns([0.6, 1, 1.3])
            with cancel_col:
                if st.button(t("cancel"), key=f"cancel_{kind}", use_container_width=True):
                    st.session_state[mode_key] = False
                    st.rerun()
            with confirm_col:
                if st.button(t("confirm_delete"), key=f"confirm_{kind}", type="primary",
                             icon=":material/delete:", use_container_width=True):
                    selected_rows = st.session_state.get(selection_key)
                    if selected_rows is not None and not selected_rows.empty:
                        ids_to_delete = [row["ID"] for _, row in selected_rows.iterrows()]
                        delete_fn(ids_to_delete)
                        st.session_state[mode_key] = False
                        st.session_state.pop(selection_key, None)
                        st.session_state[f"table_flash_{kind}"] = t("deleted_n", n=len(ids_to_delete))
                        st.rerun()
                    else:
                        st.session_state[f"table_warn_{kind}"] = t("nothing_selected")
        elif not df.empty:
            if export_name:
                _, delete_col, export_col = st.columns([0.6, 1, 1.3])
            else:
                _, delete_col = st.columns([1.9, 1])
            with delete_col:
                if st.button(t("delete"), key=f"delete_{kind}", icon=":material/delete:", use_container_width=True):
                    st.session_state[mode_key] = True
                    st.session_state.pop(selection_key, None)
                    st.rerun()
            if export_name:
                with export_col:
                    st.download_button(
                        label=t("export_excel"),
                        data=_excel_bytes(df, export_name),
                        file_name=f"{export_name.lower()}.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        icon=":material/download:",
                        type="primary",
                        use_container_width=True,
                    )

    flash = st.session_state.pop(f"table_flash_{kind}", None)
    if flash:
        st.success(flash, icon=":material/check_circle:")
    warn = st.session_state.pop(f"table_warn_{kind}", None)
    if warn:
        st.warning(warn, icon=":material/warning:")

    if df.empty:
        st.info(empty_message, icon=":material/inbox:")
        return

    st.caption(t("delete_mode_hint") if delete_mode else t("table_hint"))

    # ---- Grid ------------------------------------------------------------
    gb = GridOptionsBuilder.from_dataframe(df)
    gb.configure_default_column(resizable=True, sortable=True, filter=True)
    gb.configure_grid_options(rowHeight=40, headerHeight=42)
    if delete_mode:
        gb.configure_selection(selection_mode="multiple", use_checkbox=True, header_checkbox=True)
    else:
        gb.configure_selection(selection_mode="single")
        clickable_style = {"color": PRIMARY, "fontWeight": "600", "cursor": "pointer"}
        gb.configure_columns(clickable_columns, cellStyle=clickable_style)
    gb.configure_pagination(paginationAutoPageSize=True)

    grid_response = AgGrid(
        df,
        gridOptions=gb.build(),
        update_mode=GridUpdateMode.SELECTION_CHANGED,
        height=520,
        allow_unsafe_jscode=True,
        fit_columns_on_grid_load=True,
        key=f"grid_{kind}_{'delete' if delete_mode else 'view'}",
    )

    selected = grid_response["selected_rows"]
    if delete_mode:
        st.session_state[selection_key] = selected
    elif selected is not None and not selected.empty:
        st.query_params["page"] = detail_page
        st.query_params["id"] = selected.iloc[0]["ID"]
        st.rerun()


def render_table_section_answer(df: pd.DataFrame):
    _render_data_table(
        df,
        kind="answer",
        detail_page="answer_detail",
        clickable_columns=["ID", "File Name"],
        delete_fn=delete_answers,
        empty_message=t("empty_answers"),
    )


def render_table_section_assignment(df: pd.DataFrame):
    _render_data_table(
        df,
        kind="assignment",
        detail_page="assignment_detail",
        clickable_columns=["ID", "First Name", "Last Name"],
        delete_fn=delete_assignments,
        empty_message=t("empty_assignments"),
        export_name="Assignments",
    )
