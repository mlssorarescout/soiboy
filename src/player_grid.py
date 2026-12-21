from st_aggrid import GridOptionsBuilder, JsCode

from src.grid_theme import heat_js


# ============================================================
# CELL RENDERERS
# ============================================================

def create_strength_renderer_js(center, color_scheme, opacity):
    """
    Cell renderer for the player metric columns: the value in a chip tinted
    green (strong) or red (weak) by the column's __strength value (0-1).

    cellRendererParams per column:
        scale: multiplier on the tint (the minutes and form columns use 0.8)
        kind:  "pct" shows the value as a whole percentage, otherwise 2 decimals
    """
    return JsCode(f"""
    class MetricChipRenderer {{
        init(params) {{
            {heat_js(color_scheme["strong"], color_scheme["weak"])}
            const wrap = document.createElement("div");
            wrap.className = "sb-cell";
            const v = params.data[params.colDef.field + "__strength"];
            const value = params.value;
            if (v == null || isNaN(v) || value == null || isNaN(value)) {{
                wrap.appendChild(empty());
            }} else {{
                const scale = params.scale == null ? 1 : params.scale;
                const text = params.kind === "pct" ? Math.round(value) + "%" : Number(value).toFixed(2);
                wrap.appendChild(chip(text, (v - {center}) / {center} * scale, false, null));
            }}
            this.eGui = wrap;
        }}
        getGui() {{ return this.eGui; }}
        refresh() {{ return false; }}
    }}
    """)


def create_soi_renderer_js():
    """SOI as a rounded bar whose colour runs smoothly from red (low) to green (high)."""
    return JsCode("""
    class SoiBarRenderer {
        init(params) {
            const v = params.data.SOI_Score;
            const wrap = document.createElement("div");
            if (v == null || isNaN(v)) {
                wrap.className = "sb-empty";
                wrap.textContent = "–";
            } else {
                // Hue 0 (red) at 0.30 or below, 145 (green) at 0.95 or above
                const hue = Math.round(Math.max(0, Math.min(1, (v - 0.30) / 0.65)) * 145);
                wrap.className = "sb-bar";
                const track = document.createElement("div");
                track.className = "sb-bar-track";
                const fill = document.createElement("div");
                fill.className = "sb-bar-fill";
                fill.style.width = Math.max(2, Math.min(100, v * 100)) + "%";
                fill.style.background = "linear-gradient(90deg, hsla(" + hue + ",70%,45%,0.35), hsl(" + hue + ",72%,52%))";
                fill.style.boxShadow = "0 0 10px hsla(" + hue + ",80%,55%,0.35)";
                track.appendChild(fill);
                const label = document.createElement("span");
                label.className = "sb-bar-value";
                label.style.color = "hsl(" + hue + ",75%,66%)";
                label.textContent = Math.round(v * 100) + "%";
                wrap.appendChild(track);
                wrap.appendChild(label);
            }
            this.eGui = wrap;
        }
        getGui() { return this.eGui; }
        refresh() { return false; }
    }
    """)


# ============================================================
# GRID CONFIGURATION
# ============================================================

def configure_player_grid(grid_df, strength_columns, cell_renderer_js, strength_colors, strength_opacity):

    gb = GridOptionsBuilder.from_dataframe(grid_df)

    gb.configure_column(
        "displayName",
        pinned="left",
        width=190,
        minWidth=150,
        headerName="Player",
        cellStyle={'fontWeight': '600', 'color': '#f1f5f9'}
    )

    gb.configure_column(
        "Club",
        pinned="left",
        width=170,
        minWidth=130,
        headerName="Club",
        cellStyle={'color': '#94a3b8'}
    )

    for col_info in strength_columns:
        col_name = col_info["name"]
        display_name = col_info["display"]

        if col_name == "SOI_Score":
            gb.configure_column(
                col_name,
                headerName=display_name,
                cellRenderer=create_soi_renderer_js(),
                minWidth=220,
                flex=2,
                headerClass="ag-center-header",
                sortable=True
            )
            continue

        gb.configure_column(
            col_name,
            headerName=display_name,
            tooltipField=f"{col_name}__tooltip",
            cellRenderer=cell_renderer_js,
            cellRendererParams={
                # Next 5 used the full tint range before; the other metrics used 0.8
                "scale": 1.0 if col_name == "Next_5_Diff_Display" else 0.8,
                "kind": "pct" if col_name in ("L5_Mins_Display", "L15_Mins_Display") else "num",
            },
            cellStyle={'justifyContent': 'center'},
            minWidth=105,
            flex=1,
            headerClass="ag-center-header"
        )
        gb.configure_column(f"{col_name}__strength", hide=True)
        gb.configure_column(f"{col_name}__tooltip", hide=True)

    gb.configure_grid_options(
        tooltipShowDelay=0,
        animateRows=True,
        rowHeight=44,
        headerHeight=44,
        enableCellTextSelection=True
    )

    gb.configure_default_column(
        resizable=True,
        sortable=True,
        filter=False
    )

    return gb.build()


# ============================================================
# DATA PREP FOR GRID
# ============================================================

def prepare_player_grid_data(df):

    display_cols = ["displayName", "Club"]
    strength_columns = []

    metrics = [
        ("L5_Form_Display", "L5 Form", "Avg score over last 5 games"),
        ("L15_Form_Display", "L15 Form", "Avg score over last 15 games"),
        ("Next_5_Diff_Display", "Next 5 Fixtures", "Upcoming fixture difficulty"),
        ("L5_Mins_Display", "L5 Mins", "Last 5 games minutes / 450"),
        ("L15_Mins_Display", "L15 Mins", "Last 15 games minutes / 1350"),
        ("SOI_Score", "SOI", "Strength of Investment")
    ]

    for name, display, tooltip in metrics:
        if name in df.columns:
            display_cols.append(name)
            strength_columns.append({
                "name": name,
                "display": display,
                "tooltip": tooltip
            })

    grid_df = df[display_cols].copy()

    for col_info in strength_columns:
        col = col_info["name"]

        if col == "SOI_Score":
            continue

        strength_col = col.replace("_Display", "_Strength")

        if strength_col in df.columns:
            grid_df[f"{col}__strength"] = df[strength_col]
            grid_df[f"{col}__tooltip"] = col_info["tooltip"]

    if "SOI_Score" in grid_df.columns:
        grid_df = grid_df.sort_values("SOI_Score", ascending=False)

    return grid_df, strength_columns
