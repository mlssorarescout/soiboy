from st_aggrid import GridOptionsBuilder, JsCode

from src.grid_theme import heat_js


def create_fixture_renderer_js(center, color_scheme, opacity):
    """
    Cell renderer for the fixture difficulty grid.

    Each fixture in a cell becomes a chip: the score, a small H/A badge, and a
    green (easy) or red (hard) tint whose strength grows with the distance from
    `center`. Double gameweeks show two compact chips side by side. The Avg column
    shows one chip without a badge.

    Args:
        center: The neutral difficulty value
        color_scheme: Dictionary with 'easy' and 'hard' RGB tuples
        opacity: Multiplier for color intensity

    Returns:
        JsCode cell renderer
    """
    return JsCode(f"""
    class FixtureChipRenderer {{
        init(params) {{
            {heat_js(color_scheme["easy"], color_scheme["hard"])}
            const tint = v => (v - {center}) / {center} * {opacity};
            const wrap = document.createElement("div");
            wrap.className = "sb-cell";

            if (params.colDef.field === "Avg") {{
                const v = params.data["Avg__val"];
                wrap.appendChild(v == null || isNaN(v) ? empty() : chip(Number(v).toFixed(1), tint(v), false, null));
            }} else {{
                const label = params.value == null ? "" : String(params.value);
                const fixtures = [...label.matchAll(/(-?\\d+(?:\\.\\d+)?)\\s*\\((H|A)\\)/g)];
                if (!fixtures.length) {{
                    wrap.appendChild(empty());
                }} else {{
                    const compact = fixtures.length > 1;
                    fixtures.forEach(m => wrap.appendChild(chip(m[1], tint(parseFloat(m[1])), compact, m[2])));
                }}
            }}
            this.eGui = wrap;
        }}
        getGui() {{ return this.eGui; }}
        refresh() {{ return false; }}
    }}
    """)


def configure_grid(grid_df, gw_columns, cell_renderer_js):
    """
    Configure AG Grid options for the opponent difficulty table.

    Args:
        grid_df: DataFrame to display
        gw_columns: List of gameweek column names
        cell_renderer_js: JsCode cell renderer for the gameweek columns

    Returns:
        Dictionary of grid options
    """
    gb = GridOptionsBuilder.from_dataframe(grid_df)

    gb.configure_column(
        "Rank",
        pinned="left",
        width=64,
        minWidth=50,
        maxWidth=80,
        headerName="#",
        cellStyle={'justifyContent': 'center', 'fontWeight': '600', 'color': '#64748b'}
    )

    gb.configure_column("Rank_Sort", hide=True)

    gb.configure_column(
        "Name",
        pinned="left",
        width=190,
        minWidth=120,
        maxWidth=260,
        headerName="Team",
        cellStyle={'fontWeight': '600', 'color': '#f1f5f9'}
    )

    # Gameweek columns: wide enough for two compact chips in a double gameweek
    for col in gw_columns + ["Avg"]:
        gb.configure_column(
            col,
            headerName=col,
            tooltipField=f"{col}__tip",
            cellRenderer=cell_renderer_js,
            cellStyle={'justifyContent': 'center', 'paddingLeft': '4px', 'paddingRight': '4px'},
            width=150,
            minWidth=110,
            headerClass="ag-center-header"
        )
        gb.configure_column(f"{col}__val", hide=True)
        gb.configure_column(f"{col}__tip", hide=True)

    gb.configure_grid_options(
        tooltipShowDelay=0,
        animateRows=True,
        rowHeight=42,
        headerHeight=44,
        suppressMenuHide=False,
        enableCellTextSelection=True,
        ensureDomOrder=True,
        suppressHorizontalScroll=False,
        alwaysShowHorizontalScroll=False,
        rowSelection='multiple',
        suppressRowClickSelection=False
    )

    gb.configure_default_column(
        resizable=True,
        sortable=True,
        filter=False
    )

    return gb.build()
