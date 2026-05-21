"""Reflex 前端页面定义。

页面通过状态层调用服务层读取数据库，并以可展开表格展示每条记录。
"""

import reflex as rx

from protocolManager.services.protocol_service import fetch_table_rows, list_tables


class State(rx.State):
    """页面状态：保存可选表、当前数据和展开状态。"""

    table_options: list[str] = []
    selected_table: str = ""
    columns: list[str] = []
    preview_columns: list[str] = []
    rows: list[dict[str, str]] = []
    expanded_rows: list[bool] = []
    error_message: str = ""

    def load_tables(self) -> None:
        """加载表名，并默认读取第一张表。"""
        try:
            tables = list_tables()
            self.table_options = tables
            if not tables:
                self.selected_table = ""
                self.columns = []
                self.preview_columns = []
                self.rows = []
                self.expanded_rows = []
                self.error_message = "数据库中没有可展示的表。"
                return

            if self.selected_table not in tables:
                self.selected_table = tables[0]
            self.error_message = ""
            self.load_rows()
        except Exception as exc:  # noqa: BLE001
            self.error_message = f"加载表失败: {exc}"
            self.columns = []
            self.preview_columns = []
            self.rows = []
            self.expanded_rows = []

    def set_selected_table(self, table_name: str) -> None:
        """切换当前选择的表，并刷新数据。"""
        self.selected_table = table_name
        self.load_rows()

    def load_rows(self) -> None:
        """读取当前选择表的数据。"""
        if not self.selected_table:
            self.columns = []
            self.preview_columns = []
            self.rows = []
            self.expanded_rows = []
            return

        try:
            data_rows = fetch_table_rows(self.selected_table)
            if data_rows:
                columns = list(data_rows[0].keys())
            else:
                columns = []

            normalized_rows: list[dict[str, str]] = []
            for row in data_rows:
                normalized_row: dict[str, str] = {}
                for col in columns:
                    value = row.get(col)
                    normalized_row[col] = "" if value is None else str(value)
                normalized_rows.append(normalized_row)

            self.columns = columns
            self.preview_columns = columns[:3]
            self.rows = normalized_rows
            self.expanded_rows = [False for _ in normalized_rows]
            self.error_message = ""
        except Exception as exc:  # noqa: BLE001
            self.error_message = f"加载数据失败: {exc}"
            self.columns = []
            self.preview_columns = []
            self.rows = []
            self.expanded_rows = []

    def toggle_row(self, row_index: int) -> None:
        """展开或收起指定记录。"""
        if 0 <= row_index < len(self.expanded_rows):
            self.expanded_rows[row_index] = not self.expanded_rows[row_index]


def render_detail_table(row: dict[str, str]) -> rx.Component:
    """渲染单条记录的完整字段详情表。"""
    return rx.table.root(
        rx.table.header(
            rx.table.row(
                rx.table.column_header_cell("字段"),
                rx.table.column_header_cell("值"),
            )
        ),
        rx.table.body(
            rx.foreach(
                row,
                lambda item: rx.table.row(
                    rx.table.cell(item[0]),
                    rx.table.cell(item[1]),
                ),
            )
        ),
        variant="surface",
        size="1",
        width="100%",
    )


def render_entry_card(row: dict[str, str], row_index: int) -> rx.Component:
    """渲染单条记录的简表 + 可展开详情。"""
    return rx.box(
        rx.table.root(
            rx.table.header(
                rx.table.row(
                    rx.foreach(
                        State.preview_columns,
                        lambda col: rx.table.column_header_cell(col),
                    )
                )
            ),
            rx.table.body(
                rx.table.row(
                    rx.foreach(
                        State.preview_columns,
                        lambda col: rx.table.cell(row[col]),
                    )
                )
            ),
            variant="surface",
            size="2",
            width="100%",
        ),
        rx.button(
            rx.cond(State.expanded_rows[row_index], "收起详情", "展开详情"),
            on_click=State.toggle_row(row_index),
            margin_top="0.5rem",
            size="1",
            variant="soft",
        ),
        rx.cond(
            State.expanded_rows[row_index],
            rx.box(
                render_detail_table(row),
                padding_left="1.25rem",
                margin_top="0.75rem",
                border_left="2px solid var(--gray-6)",
            ),
        ),
        width="100%",
        padding="1rem",
        border="1px solid var(--gray-5)",
        border_radius="10px",
    )


def index() -> rx.Component:
    """数据库内容展示页。"""
    return rx.container(
        rx.color_mode.button(position="top-right"),
        rx.vstack(
            rx.heading("协议数据库内容", size="8"),
            rx.hstack(
                rx.text("选择数据表："),
                rx.select(
                    State.table_options,
                    value=State.selected_table,
                    on_change=State.set_selected_table,
                    placeholder="请选择数据表",
                    width="280px",
                ),
                rx.button("刷新", on_click=State.load_rows),
                spacing="3",
                align="center",
                wrap="wrap",
            ),
            rx.cond(
                State.error_message != "",
                rx.callout(
                    State.error_message,
                    icon="triangle_alert",
                    color_scheme="red",
                    role="alert",
                    width="100%",
                ),
            ),
            rx.cond(
                State.rows.length() > 0,
                rx.vstack(
                    rx.foreach(State.rows, render_entry_card),
                    width="100%",
                    spacing="4",
                ),
                rx.text("当前表暂无数据。", color="gray"),
            ),
            width="100%",
            max_width="1000px",
            spacing="5",
            padding_y="6",
        ),
    )


app = rx.App()
app.add_page(index, on_load=State.load_tables)
