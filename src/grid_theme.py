"""Shared dark theme for every AG Grid in the app.

st_aggrid draws each grid inside its own iframe, so CSS injected into the page
(styles.py) cannot reach it. The theme and the CSS below are passed to AgGrid()
directly: theme=GRID_THEME, custom_css=GRID_CSS.
"""
from st_aggrid import StAggridTheme

GRID_THEME = StAggridTheme(base="quartz").withParams(
    fontFamily=["Inter", "system-ui", "-apple-system", "Segoe UI", "Roboto", "sans-serif"],
    fontSize=13,
    backgroundColor="#0f1524",
    foregroundColor="#e2e8f0",
    chromeBackgroundColor="#0b1120",
    headerBackgroundColor="#0b1120",
    headerTextColor="#64748b",
    headerFontSize=11,
    headerFontWeight=600,
    accentColor="#6366f1",
    borderColor="rgba(255, 255, 255, 0.07)",
    wrapperBorder={"color": "rgba(255, 255, 255, 0.08)"},
    wrapperBorderRadius=12,
    rowBorder={"color": "rgba(255, 255, 255, 0.04)"},
    columnBorder=False,
    headerColumnBorder=False,
    rowHoverColor="rgba(99, 102, 241, 0.07)",
    selectedRowBackgroundColor="rgba(99, 102, 241, 0.16)",
    oddRowBackgroundColor="#0f1524",
    iconColor="#475569",
    spacing=6,
)

GRID_CSS = {
    # Inter is not loaded inside the grid iframe; fall back to the system UI font
    ".ag-root-wrapper, .ag-root-wrapper *": {"font-family": "Inter, system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif"},
    # Headers: small caps labels, menu icons only on hover
    ".ag-header-cell-text": {"text-transform": "uppercase", "letter-spacing": "0.07em"},
    ".ag-header-cell .ag-header-cell-menu-button, .ag-header-cell .ag-header-icon":
        {"opacity": "0", "transition": "opacity 0.15s"},
    ".ag-header-cell:hover .ag-header-cell-menu-button, .ag-header-cell:hover .ag-header-icon":
        {"opacity": "1"},
    ".ag-center-header .ag-header-cell-label": {"justify-content": "center"},
    ".ag-pinned-left-cols-container, .ag-pinned-left-header":
        {"border-right": "1px solid rgba(255, 255, 255, 0.06) !important"},
    ".ag-cell": {"display": "flex", "align-items": "center"},
    # Dark scrollbars (the default ones are bright white)
    "*": {"scrollbar-color": "#334155 #0b1120", "scrollbar-width": "thin"},
    ".ag-body-horizontal-scroll, .ag-horizontal-left-spacer, .ag-horizontal-right-spacer, .ag-body-vertical-scroll":
        {"background": "#0b1120 !important"},
    ".ag-cell-wrapper": {"width": "100%"},
    ".ag-tooltip": {
        "background-color": "#1e293b !important", "color": "#f1f5f9 !important",
        "border": "1px solid rgba(255,255,255,0.1) !important", "border-radius": "8px !important",
        "font-size": "12px", "box-shadow": "0 8px 24px rgba(0,0,0,0.45)",
    },

    # Fixture / metric chips
    ".sb-cell": {"display": "flex", "gap": "4px", "justify-content": "center",
                 "align-items": "center", "width": "100%", "overflow": "hidden"},
    ".sb-chip": {
        "display": "inline-flex", "align-items": "center", "gap": "5px",
        "padding": "3px 9px", "border-radius": "999px", "border": "1px solid transparent",
        "font-weight": "600", "font-size": "12.5px", "line-height": "18px",
        "font-variant-numeric": "tabular-nums", "white-space": "nowrap",
    },
    ".sb-chip.sb-compact": {"padding": "2px 5px", "font-size": "11px", "gap": "3px"},
    ".sb-chip.sb-compact .sb-ha": {"padding": "0 3px", "font-size": "9px"},
    ".sb-ha": {
        "font-size": "9.5px", "font-weight": "700", "letter-spacing": "0.05em",
        "padding": "0 4px", "border-radius": "4px", "line-height": "15px",
        "background": "rgba(255, 255, 255, 0.10)", "color": "rgba(241, 245, 249, 0.75)",
    },
    ".sb-empty": {"color": "#334155", "font-weight": "500"},

    # SOI bar
    ".sb-bar": {"display": "flex", "align-items": "center", "gap": "10px", "width": "100%"},
    ".sb-bar-track": {"flex": "1", "height": "8px", "border-radius": "999px",
                      "background": "rgba(255, 255, 255, 0.06)", "overflow": "hidden"},
    ".sb-bar-fill": {"height": "100%", "border-radius": "999px"},
    ".sb-bar-value": {"min-width": "38px", "text-align": "right", "font-weight": "700",
                      "font-size": "13px", "font-variant-numeric": "tabular-nums"},
}


def heat_js(rgb_good, rgb_bad):
    """JS function heat(n) -> chip style for n in [-1, 1] (positive = good)."""
    g = ",".join(map(str, rgb_good))
    b = ",".join(map(str, rgb_bad))
    return f"""
    function heat(n) {{
        n = Math.max(-1, Math.min(1, n));
        const a = Math.abs(n);
        const rgb = n >= 0 ? "{g}" : "{b}";
        return {{
            background: "rgba(" + rgb + "," + (0.06 + 0.42 * a).toFixed(3) + ")",
            border: "rgba(" + rgb + "," + (0.12 + 0.45 * a).toFixed(3) + ")",
            color: a > 0.45 ? "#ffffff" : "#e2e8f0"
        }};
    }}
    function chip(text, n, compact, badge) {{
        const s = heat(n);
        const el = document.createElement("span");
        el.className = "sb-chip" + (compact ? " sb-compact" : "");
        el.style.background = s.background;
        el.style.borderColor = s.border;
        el.style.color = s.color;
        el.appendChild(document.createTextNode(text));
        if (badge) {{
            const ha = document.createElement("span");
            ha.className = "sb-ha";
            ha.textContent = badge;
            el.appendChild(ha);
        }}
        return el;
    }}
    function empty() {{
        const el = document.createElement("span");
        el.className = "sb-empty";
        el.textContent = "–";
        return el;
    }}
    """
