import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import numpy as np

st.set_page_config(
    page_title="Nike Digital Performance",
    page_icon="👟",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
section[data-testid="stSidebar"] { display: none; }
.stApp { background: #F0F2F5; }

/* Oculta UI extra de Streamlit para ganar ancho */
div[data-testid="stToolbar"] {
    visibility: hidden;
    height: 0%;
    position: fixed;
}
div[data-testid="stDecoration"] {
    visibility: hidden;
    height: 0%;
    position: fixed;
}
div[data-testid="stStatusWidget"] {
    visibility: hidden;
    height: 0%;
    position: fixed;
}
#MainMenu {
    visibility: hidden;
    height: 0%;
}
header {
    visibility: hidden;
    height: 0%;
}
footer {
    visibility: hidden;
    height: 0%;
}

/* CONTENEDOR PRINCIPAL */
section[data-testid="stMain"] > div[data-testid="stMainBlockContainer"] {
    max-width: 1680px;
    margin: 0 auto;
    padding-top: 0.6rem;
    padding-bottom: 1.5rem;
    padding-left: 0.6rem;
    padding-right: 0.6rem;
}

.hero {
    background: linear-gradient(130deg, #111 0%, #1c1c1c 55%, #2b2b2b 100%);
    border-radius: 20px;
    padding: 22px 28px;
    margin-bottom: 16px;
}

.hero h1 {
    color: #fff;
    margin: 0;
    font-size: 2rem;
    font-weight: 800;
    letter-spacing: -.02em;
}

.hero span { color: #FF5A1F; }

.filter-bar {
    background: #fff;
    border-radius: 16px;
    padding: 10px 14px 6px 14px;
    margin-bottom: 14px;
    border: 1px solid #e4e7ec;
    box-shadow: 0 4px 16px rgba(0,0,0,.06);
}

.stSelectbox label {
    font-weight: 700 !important;
    color: #1f2937 !important;
    font-size: .84rem !important;
}

.stCheckbox label p {
    font-weight: 600 !important;
    color: #374151 !important;
    font-size: .84rem !important;
}

.kpi-card {
    background: #fff;
    border-radius: 16px;
    padding: 14px 16px 10px 16px;
    box-shadow: 0 4px 16px rgba(0,0,0,.07);
    border: 1px solid #e4e7ec;
    min-height: 92px;
}

.kpi-label {
    color: #6b7280;
    font-size: .74rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: .05em;
    margin-bottom: 4px;
}

.kpi-value {
    color: #111827;
    font-size: 1.55rem;
    font-weight: 800;
    line-height: 1.08;
    letter-spacing: -.02em;
}

.kpi-delta-pos {
    color: #16a34a;
    font-size: .78rem;
    font-weight: 700;
    margin-top: 4px;
}

.kpi-delta-neg {
    color: #dc2626;
    font-size: .78rem;
    font-weight: 700;
    margin-top: 4px;
}

.kpi-delta-neu {
    color: #9ca3af;
    font-size: .78rem;
    font-weight: 600;
    margin-top: 4px;
}

.chart-card {
    background: #fff;
    border-radius: 16px;
    padding: 12px 14px 8px 14px;
    border: 1px solid #e4e7ec;
    box-shadow: 0 4px 16px rgba(0,0,0,.06);
    margin-bottom: 14px;
}

.chart-title {
    color: #111827;
    font-size: .96rem;
    font-weight: 700;
    margin-bottom: 1px;
}

.chart-sub {
    color: #9ca3af;
    font-size: .74rem;
    margin-bottom: 6px;
}

.note {
    color: #9ca3af;
    font-size: .76rem;
    margin-top: 8px;
    text-align: center;
}
</style>
""", unsafe_allow_html=True)

# ── DATA ──────────────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    df = pd.read_excel("BD_DigitalPerformance_Alumn.xlsx", sheet_name="Digital_Performance_Data")
    df["Month"] = df["Period_Month"].str[:7]
    df["CTR"]  = df["Actual_Clicks"]       / df["Actual_Impressions"] * 100
    df["CVR"]  = df["Actual_Conversions"]  / df["Actual_Clicks"]      * 100
    df["ROAS"] = df["Revenue_USD"]         / df["Actual_Spend_USD"]
    df["CPA"]  = df["Actual_Spend_USD"]    / df["Actual_Conversions"]
    df["CPC"]  = df["Actual_Spend_USD"]    / df["Actual_Clicks"]
    return df

df = load_data()
channels_all   = sorted(df["Marketing_Channel"].unique())
objectives_all = sorted(df["Campaign_Objective"].unique())
months_all     = sorted(df["Month"].unique())

# Mapa de nombre visible → columna real
METRIC_MAP = {
    "Ingresos (Revenue)": ("Revenue_USD", "sum"),
    "Órdenes":            ("Orders",      "sum"),
    "Unidades Vendidas":  ("Units_Sold",  "sum"),
    "ROAS":               ("ROAS",        "mean"),
    "CTR":                ("CTR",         "mean"),
    "CVR":                ("CVR",         "mean"),
    "CPA":                ("CPA",         "mean"),
    "CPC":                ("CPC",         "mean"),
}
METRIC_LABELS = {
    "Ingresos (Revenue)": ("Ingresos semanales",  "Ingresos totales por semana",             "USD"),
    "Órdenes":            ("Órdenes semanales",   "Número de órdenes por semana",            "Órdenes"),
    "Unidades Vendidas":  ("Unidades vendidas",   "Unidades vendidas por semana",            "Unidades"),
    "ROAS":               ("ROAS semanal",        "Retorno sobre inversión publicitaria",    "ROAS"),
    "CTR":                ("CTR semanal",         "Click-through rate promedio por semana",  "CTR %"),
    "CVR":                ("CVR semanal",         "Tasa de conversión por semana",           "CVR %"),
    "CPA":                ("CPA semanal",         "Costo por adquisición por semana",        "USD"),
    "CPC":                ("CPC semanal",         "Costo por clic promedio por semana",      "USD"),
}

# ── HERO ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <h1>👟 Nike — <span>Digital Performance</span> Dashboard</h1>
</div>
""", unsafe_allow_html=True)

# ── FILTERS ───────────────────────────────────────────────────────────────────
st.markdown('<div class="filter-bar">', unsafe_allow_html=True)
f1, f2, f3, f4, f5 = st.columns([1.1, 1.1, 0.85, 1.1, 0.7])
with f1: sel_channel   = st.selectbox("📡 Canal de marketing",  ["Todos"] + channels_all)
with f2: sel_objective = st.selectbox("🎯 Objetivo de campaña", ["Todos"] + objectives_all)
with f3: sel_month     = st.selectbox("📅 Mes",                 ["Todos"] + months_all)
with f4: metric_opt    = st.selectbox("📊 Métrica tendencia",   list(METRIC_MAP.keys()))
with f5:
    st.markdown("<div style='height:22px'></div>", unsafe_allow_html=True)
    show_trend = st.checkbox("📈 Tendencia", value=False)
st.markdown('</div>', unsafe_allow_html=True)

metric_col, metric_agg = METRIC_MAP[metric_opt]

# ── FILTER LOGIC ──────────────────────────────────────────────────────────────
dff = df.copy()
if sel_channel   != "Todos": dff = dff[dff["Marketing_Channel"]  == sel_channel]
if sel_objective != "Todos": dff = dff[dff["Campaign_Objective"] == sel_objective]
if sel_month     != "Todos": dff = dff[dff["Month"]              == sel_month]

prev_df = pd.DataFrame()
if sel_month != "Todos" and sel_month in months_all:
    idx = months_all.index(sel_month)
    if idx > 0:
        prev = df.copy()
        if sel_channel   != "Todos": prev = prev[prev["Marketing_Channel"]  == sel_channel]
        if sel_objective != "Todos": prev = prev[prev["Campaign_Objective"] == sel_objective]
        prev_df = prev[prev["Month"] == months_all[idx - 1]]

# ── HELPERS ───────────────────────────────────────────────────────────────────
def safe_delta(curr, series, func="sum"):
    try:
        pv = float(series.sum() if func == "sum" else series.mean()) if len(series) else None
        if pv is None or pv == 0 or np.isnan(pv): return None
        return (float(curr) - pv) / pv * 100
    except: return None

def delta_html(d, inverse=False):
    if d is None or (isinstance(d, float) and np.isnan(d)):
        return '<div class="kpi-delta-neu">— sin comparativo</div>'
    arrow = "▲" if d >= 0 else "▼"
    good  = (d >= 0) != inverse
    cls   = "kpi-delta-pos" if good else "kpi-delta-neg"
    return f'<div class="{cls}">{arrow} {abs(d):.1f}% vs mes anterior</div>'

def smart_range(series, pad_top=0.18, pad_bottom=0.40):
    mn, mx = float(series.min()), float(series.max())
    rng = (mx - mn) if mx != mn else abs(mx) * 0.1 if mx != 0 else 1
    bottom = mn - rng * pad_bottom
    top    = mx + rng * pad_top
    if mn >= 0: bottom = max(0, bottom)
    return [bottom, top]

def sty(fig):
    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#111827", family="Inter, Arial"),
        margin=dict(l=8, r=8, t=22, b=8), legend_title=None,
    )
    fig.update_xaxes(showgrid=False, linecolor="#e5e7eb", tickfont=dict(size=11, color="#374151"))
    fig.update_yaxes(gridcolor="#f3f4f6", zeroline=False, linecolor="#e5e7eb", tickfont=dict(size=11))
    return fig

def bar_colors(series, mode="max_good"):
    base = "#D1D5DB"
    hi   = "#FF5A1F" if "good" in mode else "#DC2626"
    idx  = int(np.argmax(series.values)) if "max" in mode else int(np.argmin(series.values))
    c = [base] * len(series); c[idx] = hi
    return c

# ── KPIs (7 tarjetas) ─────────────────────────────────────────────────────────
rev    = dff["Revenue_USD"].sum()
spend  = dff["Actual_Spend_USD"].sum()
roas   = dff["ROAS"].mean()
ctr    = dff["CTR"].mean()
conv   = dff["Actual_Conversions"].sum()
orders = dff["Orders"].sum()
units  = dff["Units_Sold"].sum()
ps     = prev_df

kpis = [
    ("Ingresos Totales",    f"${rev:,.0f}",    safe_delta(rev,    ps["Revenue_USD"]        if len(ps) else pd.Series(dtype=float)), False),
    ("Inversión Real",      f"${spend:,.0f}",  safe_delta(spend,  ps["Actual_Spend_USD"]   if len(ps) else pd.Series(dtype=float)), True),
    ("ROAS Promedio",       f"{roas:.2f}x",    safe_delta(roas,   ps["ROAS"]               if len(ps) else pd.Series(dtype=float), "mean"), False),
    ("CTR Promedio",        f"{ctr:.2f}%",     safe_delta(ctr,    ps["CTR"]                if len(ps) else pd.Series(dtype=float), "mean"), False),
    ("Conversiones",        f"{conv:,.0f}",    safe_delta(conv,   ps["Actual_Conversions"] if len(ps) else pd.Series(dtype=float)), False),
    ("Órdenes",             f"{orders:,.0f}",  safe_delta(orders, ps["Orders"]             if len(ps) else pd.Series(dtype=float)), False),
    ("Unidades Vendidas",   f"{units:,.0f}",   safe_delta(units,  ps["Units_Sold"]         if len(ps) else pd.Series(dtype=float)), False),
]

for col, (label, val, d, inv) in zip(st.columns(7), kpis):
    with col:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{val}</div>
            {delta_html(d, inv)}
        </div>""", unsafe_allow_html=True)

st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

# ── ROW 1: Revenue | ROAS | CPA ───────────────────────────────────────────────
c1, c2, c3 = st.columns(3)

with c1:
    st.markdown('<div class="chart-card"><div class="chart-title">Ingresos por canal</div><div class="chart-sub">Canal con mayor aportación en naranja</div>', unsafe_allow_html=True)
    d = dff.groupby("Marketing_Channel", as_index=False)["Revenue_USD"].sum().sort_values("Revenue_USD", ascending=False)
    fig = go.Figure(go.Bar(
        x=d["Marketing_Channel"], y=d["Revenue_USD"],
        marker_color=bar_colors(d["Revenue_USD"], "max_good"),
        text=[f"${v/1e6:.1f}M" for v in d["Revenue_USD"]],
        textposition="outside", textfont=dict(color="#111827", size=11), cliponaxis=False
    ))
    sty(fig)
    fig.update_layout(yaxis_title="USD", yaxis=dict(range=smart_range(d["Revenue_USD"])))
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

with c2:
    st.markdown('<div class="chart-card"><div class="chart-title">ROAS por canal</div><div class="chart-sub">Mayor retorno publicitario en naranja</div>', unsafe_allow_html=True)
    d = dff.groupby("Marketing_Channel", as_index=False)["ROAS"].mean().sort_values("ROAS", ascending=False)
    fig = go.Figure(go.Bar(
        x=d["Marketing_Channel"], y=d["ROAS"],
        marker_color=bar_colors(d["ROAS"], "max_good"),
        text=[f"{v:.2f}x" for v in d["ROAS"]],
        textposition="outside", textfont=dict(color="#111827", size=11), cliponaxis=False
    ))
    sty(fig)
    fig.update_layout(yaxis_title="ROAS", yaxis=dict(range=smart_range(d["ROAS"])))
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

with c3:
    st.markdown('<div class="chart-card"><div class="chart-title">CPA por canal</div><div class="chart-sub">Canal más eficiente (menor costo) en naranja</div>', unsafe_allow_html=True)
    d = dff.groupby("Marketing_Channel", as_index=False)["CPA"].mean().sort_values("CPA", ascending=True)
    fig = go.Figure(go.Bar(
        x=d["Marketing_Channel"], y=d["CPA"],
        marker_color=bar_colors(d["CPA"], "min_good"),
        text=[f"${v:.1f}" for v in d["CPA"]],
        textposition="outside", textfont=dict(color="#111827", size=11), cliponaxis=False
    ))
    sty(fig)
    fig.update_layout(yaxis_title="CPA (USD)", yaxis=dict(range=smart_range(d["CPA"])))
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

# ── ROW 2: Tendencia | Donut | Presupuesto ────────────────────────────────────
c4, c5, c6 = st.columns(3)

with c4:
    title, sub, ytitle = METRIC_LABELS[metric_opt]
    st.markdown(f'<div class="chart-card"><div class="chart-title">{title}</div><div class="chart-sub">{sub}</div>', unsafe_allow_html=True)

    trend = dff.groupby("Period_Month", as_index=False)[metric_col].agg(metric_agg).sort_values("Period_Month")
    line_color = "#FF5A1F" if sel_channel != "Todos" else "#111111"
    fill_color = "rgba(255,90,31,.08)" if sel_channel != "Todos" else "rgba(17,17,17,.05)"

    fig = go.Figure(go.Scatter(
        x=trend["Period_Month"], y=trend[metric_col],
        mode="lines+markers",
        line=dict(color=line_color, width=2.5),
        marker=dict(size=7, color=line_color, line=dict(width=1.5, color="#fff")),
        fill="tozeroy", fillcolor=fill_color,
        hovertemplate="Semana: %{x}<br>" + metric_opt + ": %{y:.2f}<extra></extra>"
    ))

    if show_trend and len(trend) >= 2:
        x_idx  = np.arange(len(trend))
        coeffs = np.polyfit(x_idx, trend[metric_col].values, 1)
        y_fit  = np.polyval(coeffs, x_idx)
        direction = "↗ subiendo" if coeffs[0] > 0 else "↘ bajando"
        fig.add_trace(go.Scatter(
            x=trend["Period_Month"], y=y_fit,
            mode="lines", name=f"Tendencia ({direction})",
            line=dict(color="#FF5A1F", width=2, dash="dot"),
            hoverinfo="skip"
        ))
        fig.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.02,
                                      xanchor="right", x=1, font=dict(size=10)))

    sty(fig)
    fig.update_xaxes(tickangle=-45, tickfont=dict(size=8.5))
    fig.update_yaxes(title=ytitle, range=smart_range(trend[metric_col], pad_top=0.18, pad_bottom=0.25))
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

with c5:
    st.markdown('<div class="chart-card"><div class="chart-title">Mix de ingresos por objetivo</div><div class="chart-sub">Participación porcentual de cada objetivo</div>', unsafe_allow_html=True)
    d = dff.groupby("Campaign_Objective", as_index=False)["Revenue_USD"].sum().sort_values("Revenue_USD", ascending=False)
    fig = go.Figure(go.Pie(
        labels=d["Campaign_Objective"], values=d["Revenue_USD"], hole=.62,
        marker=dict(colors=["#111111","#6B7280","#FF5A1F"]),
        textinfo="percent+label", textfont=dict(size=12),
        hovertemplate="<b>%{label}</b><br>$%{value:,.0f}<br>%{percent}<extra></extra>"
    ))
    sty(fig)
    fig.update_layout(showlegend=False, margin=dict(l=8, r=8, t=8, b=8))
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

with c6:
    st.markdown('<div class="chart-card"><div class="chart-title">Presupuesto: planeado vs ejecutado</div><div class="chart-sub">Variación de gasto real contra presupuesto por canal</div>', unsafe_allow_html=True)
    d = dff.groupby("Marketing_Channel", as_index=False)[["Planned_Budget_USD","Actual_Spend_USD"]].sum()
    combined = pd.concat([d["Planned_Budget_USD"], d["Actual_Spend_USD"]])
    fig = go.Figure()
    fig.add_bar(x=d["Marketing_Channel"], y=d["Planned_Budget_USD"],
                name="Planeado", marker_color="#D1D5DB",
                texttemplate="%{y:.2s}", textposition="outside",
                textfont=dict(color="#6B7280", size=10), cliponaxis=False)
    fig.add_bar(x=d["Marketing_Channel"], y=d["Actual_Spend_USD"],
                name="Ejecutado", marker_color="#111111",
                texttemplate="%{y:.2s}", textposition="outside",
                textfont=dict(color="#111827", size=10), cliponaxis=False)
    sty(fig)
    fig.update_layout(barmode="group", yaxis_title="USD",
                      yaxis=dict(range=smart_range(combined)),
                      legend=dict(orientation="h", yanchor="bottom", y=1.02,
                                  xanchor="right", x=1, font=dict(size=10)))
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

# ── ROW 3: CTR | Scatter | Heatmap ───────────────────────────────────────────
c7, c8, c9 = st.columns(3)

with c7:
    st.markdown('<div class="chart-card"><div class="chart-title">CTR por canal</div><div class="chart-sub">Mayor tasa de clics en naranja</div>', unsafe_allow_html=True)
    d = dff.groupby("Marketing_Channel", as_index=False)["CTR"].mean().sort_values("CTR", ascending=False)
    fig = go.Figure(go.Bar(
        x=d["Marketing_Channel"], y=d["CTR"],
        marker_color=bar_colors(d["CTR"], "max_good"),
        text=[f"{v:.2f}%" for v in d["CTR"]],
        textposition="outside", textfont=dict(color="#111827", size=11), cliponaxis=False
    ))
    sty(fig)
    fig.update_layout(yaxis_title="CTR %", yaxis=dict(range=smart_range(d["CTR"])))
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

with c8:
    st.markdown('<div class="chart-card"><div class="chart-title">Eficiencia: ROAS vs CPA</div><div class="chart-sub">Tamaño de burbuja = ingresos generados</div>', unsafe_allow_html=True)
    d = dff.groupby("Marketing_Channel", as_index=False).agg({"ROAS":"mean","CPA":"mean","Revenue_USD":"sum"})
    # Escala por área (sqrt) para que diferencias pequeñas sean visibles
    mn_rev = d["Revenue_USD"].min()
    mx_rev = d["Revenue_USD"].max()
    # Normaliza 0-1 con sqrt para exagerar diferencias relativas
    d["rev_norm"] = (d["Revenue_USD"] - mn_rev) / (mx_rev - mn_rev + 1e-9)
    d["rev_sqrt"] = np.sqrt(d["rev_norm"])
    SIZE_MIN, SIZE_MAX = 22, 75   # rango de diámetro en píxeles
    d["bubble_size"] = SIZE_MIN + d["rev_sqrt"] * (SIZE_MAX - SIZE_MIN)

    fig = go.Figure()
    # Burbujas sin texto (para evitar clipping)
    fig.add_trace(go.Scatter(
        x=d["CPA"], y=d["ROAS"],
        mode="markers",
        marker=dict(
            size=d["bubble_size"],
            color="#FF5A1F", opacity=.85,
            line=dict(width=2, color="#111111"),
            sizemode="diameter",
            sizeref=1
        ),
        customdata=np.stack([d["Marketing_Channel"], d["Revenue_USD"]], axis=-1),
        hovertemplate="<b>%{customdata[0]}</b><br>CPA: $%{x:.1f}<br>ROAS: %{y:.2f}x<br>Revenue: $%{customdata[1]:,.0f}<extra></extra>",
        showlegend=False
    ))
    # Anotaciones manuales con autoposicion inteligente
    for _, row in d.iterrows():
        fig.add_annotation(
            x=row["CPA"], y=row["ROAS"],
            text=row["Marketing_Channel"],
            showarrow=False,
            font=dict(size=11, color="#111827", family="Inter, Arial"),
            bgcolor="rgba(255,255,255,0.75)",
            borderpad=3,
            yshift=row["bubble_size"] / 2 + 8,
            xanchor="center"
        )
    sty(fig)
    fig.update_layout(showlegend=False)
    # Padding extra en X para que no se corten anotaciones en los bordes
    x_pad = (d["CPA"].max() - d["CPA"].min()) * 0.35
    y_pad = (d["ROAS"].max() - d["ROAS"].min()) * 0.45
    fig.update_xaxes(title="CPA (USD)",
                     range=[d["CPA"].min() - x_pad, d["CPA"].max() + x_pad])
    fig.update_yaxes(title="ROAS",
                     range=[d["ROAS"].min() - y_pad * 0.3, d["ROAS"].max() + y_pad])
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

with c9:
    st.markdown('<div class="chart-card"><div class="chart-title">Mapa de calor — CTR semanal</div><div class="chart-sub">Intensidad naranja = mayor CTR</div>', unsafe_allow_html=True)
    d = dff.groupby(["Marketing_Channel","Period_Month"], as_index=False)["CTR"].mean()
    pivot = d.pivot(index="Marketing_Channel", columns="Period_Month", values="CTR")
    fig = px.imshow(
        pivot,
        color_continuous_scale=[[0,"#F9FAFB"],[0.4,"#FDBA74"],[0.75,"#F97316"],[1,"#FF5A1F"]],
        aspect="auto", template="plotly_white",
        labels=dict(x="Semana", y="Canal", color="CTR %")
    )
    sty(fig)
    fig.update_xaxes(tickangle=-45, tickfont=dict(size=8))
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

st.markdown('<p class="note">🟠 Naranja = valor destacado positivo &nbsp;|&nbsp; 🔴 Rojo = requiere atención &nbsp;|&nbsp; ▲ Verde / ▼ Rojo en KPIs según impacto del cambio</p>', unsafe_allow_html=True)
