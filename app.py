"""
Unified TradFi & DeFi Portfolio Disclosure Dashboard
Broadridge Financial Solutions — Project Drona Capstone
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from modules.loader import load_all

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Unified Portfolio Dashboard — Broadridge",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
# STYLES
# ─────────────────────────────────────────────
st.markdown("""
<style>
  [data-testid="stAppViewContainer"] { background: #0f1117; }
  [data-testid="stSidebar"] { background: #161b27; border-right: 1px solid #2a3448; }
  .metric-card {
    background: linear-gradient(135deg, #1a2236 0%, #1e2d44 100%);
    border: 1px solid #2a3a5c;
    border-radius: 12px;
    padding: 20px 24px;
    text-align: center;
    margin-bottom: 8px;
  }
  .metric-card .label { color: #8899bb; font-size: 12px; font-weight: 600;
    text-transform: uppercase; letter-spacing: 1px; margin-bottom: 6px; }
  .metric-card .value { color: #e8f0fe; font-size: 26px; font-weight: 700; }
  .metric-card .sub { color: #4a9eff; font-size: 12px; margin-top: 4px; }
  .section-header {
    color: #4a9eff; font-size: 14px; font-weight: 700;
    text-transform: uppercase; letter-spacing: 2px;
    border-bottom: 2px solid #2a3a5c; padding-bottom: 8px; margin: 20px 0 16px 0;
  }
  .status-matched   { background:#1a4a2e; color:#4ade80; padding:3px 10px; border-radius:20px; font-size:12px; font-weight:600; }
  .status-mismatch  { background:#4a1a1a; color:#f87171; padding:3px 10px; border-radius:20px; font-size:12px; font-weight:600; }
  .status-pending   { background:#3a3a1a; color:#fbbf24; padding:3px 10px; border-radius:20px; font-size:12px; font-weight:600; }
  .status-only      { background:#1a2a4a; color:#93c5fd; padding:3px 10px; border-radius:20px; font-size:12px; font-weight:600; }
  .alert-box { background:#2d1b1b; border:1px solid #7f1d1d; border-radius:8px; padding:12px 16px; margin:8px 0; color:#fca5a5; font-size:13px; }
  .info-box  { background:#1b2d1b; border:1px solid #14532d; border-radius:8px; padding:12px 16px; margin:8px 0; color:#86efac; font-size:13px; }
  .audit-row { background:#161b27; border:1px solid #2a3448; border-radius:6px; padding:10px 14px; margin:5px 0; font-size:13px; }
  div[data-testid="stDataFrame"] { border-radius:8px; overflow:hidden; }
  .stTabs [data-baseweb="tab-list"] { background:#161b27; border-radius:8px; gap:4px; }
  .stTabs [data-baseweb="tab"] { color:#8899bb; font-weight:600; }
  .stTabs [aria-selected="true"] { color:#4a9eff !important; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# LOAD DATA
# ─────────────────────────────────────────────
@st.cache_data(ttl=300)
def get_data():
    return load_all()

with st.spinner("Loading portfolio data..."):
    data = get_data()

tradfi_pos    = data["tradfi_positions"]
tradfi_tx     = data["tradfi_transactions"]
tradfi_prices = data["tradfi_prices"]
defi_pos      = data["defi_positions"]
defi_tx       = data["defi_transactions"]
defi_prices   = data["defi_prices"]
defi_protocols= data["defi_protocols"]
unified       = data["unified"]
summary       = data["summary"]
pos_recon     = data["position_recon"]
val_recon     = data["valuation_recon"]
audit_log     = data["audit_log"]

# ─────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────
with st.sidebar:
    st.image("https://upload.wikimedia.org/wikipedia/commons/thumb/6/6b/Broadridge_logo.svg/320px-Broadridge_logo.svg.png", width=160)
    st.markdown("---")
    st.markdown("### 🏦 Portfolio Dashboard")
    st.markdown(f"**As of:** {summary['as_of']}")
    st.markdown("---")

    page = st.radio("Navigation", [
        "📊 Overview",
        "💼 Holdings",
        "📈 Analytics",
        "⚖️ Reconciliation",
        "🔍 Audit Trail",
        "📋 Transactions",
    ])
    st.markdown("---")

    # Filters
    st.markdown("### Filters")
    accounts = ["All Accounts"] + sorted(unified["account_id"].unique().tolist())
    sel_account = st.selectbox("Account", accounts)
    sources = ["All Sources", "TradFi", "DeFi"]
    sel_source = st.selectbox("Source", sources)

    st.markdown("---")
    st.caption("Broadridge Financial Solutions\nProject Drona Capstone 2025")

    if st.button("🔄 Refresh Data", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

# Apply filters
filt = unified.copy()
if sel_account != "All Accounts":
    filt = filt[filt["account_id"] == sel_account]
if sel_source != "All Sources":
    filt = filt[filt["source_system"] == sel_source]

# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────
CHART_COLORS = ["#4a9eff", "#f59e0b", "#10b981", "#8b5cf6", "#f43f5e", "#06b6d4"]
DARK_BG = "#0f1117"
CARD_BG = "#1a2236"
GRID_COLOR = "#2a3448"
TEXT_COLOR = "#c8d8f0"

def dark_fig(fig):
    fig.update_layout(
        paper_bgcolor=DARK_BG, plot_bgcolor=CARD_BG,
        font_color=TEXT_COLOR, font_family="Arial",
        margin=dict(l=20, r=20, t=40, b=20),
        legend=dict(bgcolor=CARD_BG, bordercolor=GRID_COLOR, borderwidth=1),
    )
    fig.update_xaxes(gridcolor=GRID_COLOR, zerolinecolor=GRID_COLOR, showline=False)
    fig.update_yaxes(gridcolor=GRID_COLOR, zerolinecolor=GRID_COLOR, showline=False)
    return fig

def metric_card(label, value, sub=""):
    return f"""<div class="metric-card">
      <div class="label">{label}</div>
      <div class="value">{value}</div>
      <div class="sub">{sub}</div>
    </div>"""

def fmt_usd(v):
    if v >= 1_000_000:
        return f"${v/1_000_000:.2f}M"
    elif v >= 1_000:
        return f"${v/1_000:.1f}K"
    return f"${v:.2f}"

# ═══════════════════════════════════════════════════════════
# PAGE: OVERVIEW
# ═══════════════════════════════════════════════════════════
if page == "📊 Overview":
    st.markdown("## 📊 Portfolio Overview")
    st.caption("Unified view of Traditional Finance and Decentralized Finance holdings")

    # KPI Row
    c1, c2, c3, c4, c5, c6 = st.columns(6)
    with c1: st.markdown(metric_card("Total Value (USD)", fmt_usd(summary["total_value_usd"]), f"≈ ₹{summary['total_value_inr']/1e6:.1f}M INR"), unsafe_allow_html=True)
    with c2: st.markdown(metric_card("TradFi Value", fmt_usd(summary["tradfi_value_usd"]), f"{summary['tradfi_pct']}% of portfolio"), unsafe_allow_html=True)
    with c3: st.markdown(metric_card("DeFi Value", fmt_usd(summary["defi_value_usd"]), f"{summary['defi_pct']}% of portfolio"), unsafe_allow_html=True)
    with c4: st.markdown(metric_card("Positions", str(summary["num_positions"]), "Across all accounts"), unsafe_allow_html=True)
    with c5: st.markdown(metric_card("Accounts", str(summary["num_accounts"]), "Institutional clients"), unsafe_allow_html=True)
    with c6:
        n_alerts = len(pos_recon[pos_recon["status"] == "MISMATCH"]) if len(pos_recon) else 0
        st.markdown(metric_card("Recon Alerts", str(n_alerts), "Mismatches detected"), unsafe_allow_html=True)

    st.markdown("---")

    col1, col2 = st.columns([1, 1])

    with col1:
        st.markdown('<div class="section-header">Asset Class Allocation</div>', unsafe_allow_html=True)
        alloc = filt.groupby("source_system")["value_usd"].sum().reset_index()
        fig = px.pie(alloc, values="value_usd", names="source_system",
                     color_discrete_sequence=["#4a9eff", "#f59e0b"],
                     hole=0.55)
        fig.update_traces(textposition="outside", textfont_size=13)
        fig.update_layout(showlegend=True, height=320,
                          annotations=[dict(text=f"<b>{fmt_usd(filt['value_usd'].sum())}</b>", x=0.5, y=0.5, font_size=16, showarrow=False, font_color=TEXT_COLOR)])
        dark_fig(fig)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown('<div class="section-header">Asset Type Breakdown</div>', unsafe_allow_html=True)
        type_alloc = filt.groupby("asset_type")["value_usd"].sum().reset_index().sort_values("value_usd", ascending=True)
        fig2 = px.bar(type_alloc, y="asset_type", x="value_usd", orientation="h",
                      color="value_usd", color_continuous_scale=["#1a3a6c", "#4a9eff"],
                      labels={"value_usd": "Value (USD)", "asset_type": ""})
        fig2.update_coloraxes(showscale=False)
        fig2.update_layout(height=320)
        dark_fig(fig2)
        st.plotly_chart(fig2, use_container_width=True)

    col3, col4 = st.columns([1, 1])

    with col3:
        st.markdown('<div class="section-header">Top 10 Holdings by Value</div>', unsafe_allow_html=True)
        top10 = filt.groupby(["asset_id", "asset_name", "source_system"])["value_usd"].sum().reset_index()
        top10 = top10.nlargest(10, "value_usd")
        fig3 = px.bar(top10, x="asset_id", y="value_usd", color="source_system",
                      color_discrete_map={"TradFi": "#4a9eff", "DeFi": "#f59e0b"},
                      labels={"value_usd": "Value (USD)", "asset_id": "Asset"},
                      text_auto=".2s")
        fig3.update_layout(height=300, barmode="stack")
        dark_fig(fig3)
        st.plotly_chart(fig3, use_container_width=True)

    with col4:
        st.markdown('<div class="section-header">Holdings by Account</div>', unsafe_allow_html=True)
        acc_val = filt.groupby(["account_id", "source_system"])["value_usd"].sum().reset_index()
        fig4 = px.bar(acc_val, x="account_id", y="value_usd", color="source_system",
                      color_discrete_map={"TradFi": "#4a9eff", "DeFi": "#f59e0b"},
                      labels={"value_usd": "Value (USD)", "account_id": "Account"},
                      barmode="stack", text_auto=".2s")
        fig4.update_layout(height=300)
        dark_fig(fig4)
        st.plotly_chart(fig4, use_container_width=True)

    # Sector heatmap
    st.markdown('<div class="section-header">Sector Exposure</div>', unsafe_allow_html=True)
    sector = filt.groupby(["sector", "source_system"])["value_usd"].sum().reset_index()
    fig5 = px.treemap(sector, path=["source_system", "sector"], values="value_usd",
                      color="value_usd", color_continuous_scale=["#1a2d6c", "#4a9eff", "#00d4ff"],
                      labels={"value_usd": "USD Value"})
    fig5.update_layout(height=320)
    dark_fig(fig5)
    st.plotly_chart(fig5, use_container_width=True)


# ═══════════════════════════════════════════════════════════
# PAGE: HOLDINGS
# ═══════════════════════════════════════════════════════════
elif page == "💼 Holdings":
    st.markdown("## 💼 Holdings Detail")

    tab1, tab2, tab3 = st.tabs(["🏦 All Holdings", "📈 TradFi Positions", "🔗 DeFi Positions"])

    with tab1:
        st.markdown(f"**{len(filt)} positions** | Total: **{fmt_usd(filt['value_usd'].sum())}**")
        display = filt[["account_id", "asset_id", "asset_name", "asset_type", "asset_class",
                         "exchange_chain", "sector", "quantity", "price_native",
                         "value_usd", "currency_native", "source_system"]].copy()
        display["value_usd"] = display["value_usd"].map(lambda x: f"${x:,.2f}")
        display["price_native"] = display["price_native"].map(lambda x: f"{x:,.4f}")
        display.columns = ["Account", "Asset ID", "Name", "Type", "Class",
                            "Exchange/Chain", "Sector", "Quantity", "Price",
                            "Value (USD)", "Currency", "Source"]
        st.dataframe(display, use_container_width=True, height=460)

    with tab2:
        tf = filt[filt["source_system"] == "TradFi"].copy()
        st.markdown(f"**{len(tf)} TradFi positions** | Value: **{fmt_usd(tf['value_usd'].sum())}**")
        cols = ["account_id", "asset_id", "asset_name", "asset_type", "exchange_chain",
                "sector", "quantity", "price_native", "value_usd", "value_inr", "currency_native"]
        d = tf[cols].copy()
        d["value_usd"] = d["value_usd"].map(lambda x: f"${x:,.2f}")
        d["value_inr"] = d["value_inr"].map(lambda x: f"₹{x:,.2f}")
        d["price_native"] = d["price_native"].map(lambda x: f"{x:,.2f}")
        d.columns = ["Account", "Asset ID", "Name", "Type", "Exchange", "Sector", "Qty", "Price", "Value USD", "Value INR", "CCY"]
        st.dataframe(d, use_container_width=True, height=420)

        # Price chart
        st.markdown("#### Price History — Select Asset")
        tf_assets = sorted(tradfi_prices["asset_id"].unique().tolist())
        sel_asset = st.selectbox("Asset", tf_assets, key="tf_price_sel")
        px_data = tradfi_prices[tradfi_prices["asset_id"] == sel_asset].copy()
        px_data["date"] = pd.to_datetime(px_data["date"])
        fig = px.line(px_data, x="date", y="price", title=f"{sel_asset} Price History",
                      color_discrete_sequence=["#4a9eff"])
        fig.update_traces(line_width=2)
        dark_fig(fig)
        st.plotly_chart(fig, use_container_width=True)

    with tab3:
        df = filt[filt["source_system"] == "DeFi"].copy()
        st.markdown(f"**{len(df)} DeFi positions** | Value: **{fmt_usd(df['value_usd'].sum())}**")
        cols = ["account_id", "asset_id", "asset_name", "asset_type", "exchange_chain",
                "sector", "quantity", "price_native", "value_usd"]
        d = df[cols].copy()
        d["value_usd"] = d["value_usd"].map(lambda x: f"${x:,.2f}")
        d["price_native"] = d["price_native"].map(lambda x: f"{x:,.4f}")
        d.columns = ["Account", "Token", "Name", "Type", "Chain", "Protocol", "Quantity", "Price USD", "Value USD"]
        st.dataframe(d, use_container_width=True, height=360)

        # DeFi Protocol Breakdown
        st.markdown("#### DeFi Protocol Positions")
        if len(defi_protocols) > 0:
            fig = px.bar(defi_protocols, x="name", y="value_usd",
                         color="type", color_discrete_sequence=CHART_COLORS,
                         labels={"value_usd": "Value (USD)", "name": "Protocol"},
                         text_auto=".2s")
            dark_fig(fig)
            st.plotly_chart(fig, use_container_width=True)

        # Token Price History
        st.markdown("#### Token Price History")
        defi_assets = sorted(defi_prices["asset_id"].unique().tolist())
        sel_token = st.selectbox("Token", defi_assets, key="df_price_sel")
        px_data2 = defi_prices[defi_prices["asset_id"] == sel_token].copy()
        px_data2["date"] = pd.to_datetime(px_data2["date"])
        fig2 = px.area(px_data2, x="date", y="price_usd", title=f"{sel_token} Price (USD)",
                       color_discrete_sequence=["#f59e0b"])
        fig2.update_traces(line_width=2, fillcolor="rgba(245,158,11,0.15)")
        dark_fig(fig2)
        st.plotly_chart(fig2, use_container_width=True)


# ═══════════════════════════════════════════════════════════
# PAGE: ANALYTICS
# ═══════════════════════════════════════════════════════════
elif page == "📈 Analytics":
    st.markdown("## 📈 Portfolio Analytics & Exposure Analysis")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown('<div class="section-header">TradFi vs DeFi Over Time (Simulated)</div>', unsafe_allow_html=True)
        # Simulate 90-day portfolio value
        dates = pd.date_range(end=datetime.today(), periods=90, freq="D")
        tf_val = summary["tradfi_value_usd"]
        df_val = summary["defi_value_usd"]
        tf_series = tf_val * np.cumprod(1 + np.random.normal(0.0003, 0.008, 90))[::-1][::-1]
        df_series = df_val * np.cumprod(1 + np.random.normal(0.0005, 0.02, 90))[::-1][::-1]
        ts_df = pd.DataFrame({"Date": dates, "TradFi": tf_series, "DeFi": df_series})
        ts_df["Total"] = ts_df["TradFi"] + ts_df["DeFi"]

        fig = go.Figure()
        fig.add_trace(go.Scatter(x=ts_df["Date"], y=ts_df["TradFi"], name="TradFi",
                                  fill="tozeroy", line=dict(color="#4a9eff", width=2),
                                  fillcolor="rgba(74,158,255,0.15)"))
        fig.add_trace(go.Scatter(x=ts_df["Date"], y=ts_df["DeFi"], name="DeFi",
                                  fill="tozeroy", line=dict(color="#f59e0b", width=2),
                                  fillcolor="rgba(245,158,11,0.15)"))
        fig.update_layout(height=320, title="Portfolio Value Over Time")
        dark_fig(fig)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown('<div class="section-header">Currency Exposure</div>', unsafe_allow_html=True)
        ccy = filt.groupby("currency_native")["value_usd"].sum().reset_index()
        fig2 = px.pie(ccy, values="value_usd", names="currency_native",
                      color_discrete_sequence=CHART_COLORS, hole=0.4)
        fig2.update_layout(height=320)
        dark_fig(fig2)
        st.plotly_chart(fig2, use_container_width=True)

    col3, col4 = st.columns(2)

    with col3:
        st.markdown('<div class="section-header">Chain / Exchange Distribution</div>', unsafe_allow_html=True)
        chain = filt.groupby("exchange_chain")["value_usd"].sum().reset_index().sort_values("value_usd", ascending=False)
        fig3 = px.bar(chain, x="exchange_chain", y="value_usd",
                      color_discrete_sequence=["#10b981"],
                      labels={"value_usd": "Value (USD)", "exchange_chain": "Exchange / Chain"},
                      text_auto=".2s")
        fig3.update_layout(height=300)
        dark_fig(fig3)
        st.plotly_chart(fig3, use_container_width=True)

    with col4:
        st.markdown('<div class="section-header">Concentration Risk (Top 10 Assets)</div>', unsafe_allow_html=True)
        conc = filt.groupby("asset_id")["value_usd"].sum().reset_index().nlargest(10, "value_usd")
        conc["pct"] = conc["value_usd"] / filt["value_usd"].sum() * 100
        fig4 = px.bar(conc, x="asset_id", y="pct", text_auto=".1f",
                      color="pct", color_continuous_scale=["#1a4a6c", "#f43f5e"],
                      labels={"pct": "% of Portfolio", "asset_id": "Asset"})
        fig4.update_coloraxes(showscale=False)
        fig4.update_layout(height=300)
        dark_fig(fig4)
        st.plotly_chart(fig4, use_container_width=True)

    # Asset type donut grid
    st.markdown('<div class="section-header">Asset Type Composition by Source</div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        tf_types = filt[filt["source_system"] == "TradFi"].groupby("asset_type")["value_usd"].sum().reset_index()
        fig5 = px.pie(tf_types, values="value_usd", names="asset_type",
                      title="TradFi Composition", hole=0.5,
                      color_discrete_sequence=["#4a9eff","#0ea5e9","#7dd3fc","#bae6fd"])
        dark_fig(fig5)
        st.plotly_chart(fig5, use_container_width=True)
    with c2:
        df_types = filt[filt["source_system"] == "DeFi"].groupby("asset_type")["value_usd"].sum().reset_index()
        fig6 = px.pie(df_types, values="value_usd", names="asset_type",
                      title="DeFi Composition", hole=0.5,
                      color_discrete_sequence=["#f59e0b","#fb923c","#fbbf24","#fde68a"])
        dark_fig(fig6)
        st.plotly_chart(fig6, use_container_width=True)


# ═══════════════════════════════════════════════════════════
# PAGE: RECONCILIATION
# ═══════════════════════════════════════════════════════════
elif page == "⚖️ Reconciliation":
    st.markdown("## ⚖️ Reconciliation Engine")
    st.caption("Cross-validates TradFi custodial records against DeFi on-chain data")

    if len(pos_recon) > 0:
        matched   = len(pos_recon[pos_recon["status"] == "MATCHED"])
        mismatched= len(pos_recon[pos_recon["status"] == "MISMATCH"])
        tf_only   = len(pos_recon[pos_recon["status"] == "TRADFI_ONLY"])
        df_only   = len(pos_recon[pos_recon["status"] == "DEFI_ONLY"])

        c1,c2,c3,c4 = st.columns(4)
        with c1: st.markdown(metric_card("✅ Matched", str(matched), "Within tolerance"), unsafe_allow_html=True)
        with c2: st.markdown(metric_card("❌ Mismatches", str(mismatched), "Require investigation"), unsafe_allow_html=True)
        with c3: st.markdown(metric_card("🏦 TradFi Only", str(tf_only), "No DeFi counterpart"), unsafe_allow_html=True)
        with c4: st.markdown(metric_card("🔗 DeFi Only", str(df_only), "No TradFi counterpart"), unsafe_allow_html=True)

        st.markdown("---")

        # Status chart
        col1, col2 = st.columns([1, 2])
        with col1:
            status_counts = pos_recon["status"].value_counts().reset_index()
            status_counts.columns = ["Status", "Count"]
            color_map = {"MATCHED": "#10b981", "MISMATCH": "#f43f5e", "TRADFI_ONLY": "#4a9eff", "DEFI_ONLY": "#f59e0b"}
            fig = px.pie(status_counts, values="Count", names="Status",
                         color="Status", color_discrete_map=color_map, hole=0.5)
            fig.update_layout(height=280, title="Reconciliation Status")
            dark_fig(fig)
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.markdown("#### Position Reconciliation Report")
            disp = pos_recon[["recon_id","account_id","asset_id","tradfi_value_usd",
                               "defi_value_usd","difference_usd","difference_pct","status","severity","notes"]].copy()
            disp["tradfi_value_usd"] = disp["tradfi_value_usd"].map(lambda x: f"${x:,.2f}")
            disp["defi_value_usd"]   = disp["defi_value_usd"].map(lambda x: f"${x:,.2f}")
            disp["difference_usd"]   = disp["difference_usd"].map(lambda x: f"${x:,.2f}")
            disp["difference_pct"]   = disp["difference_pct"].map(lambda x: f"{x:.2f}%")
            disp.columns = ["ID", "Account", "Asset", "TradFi $", "DeFi $", "Diff $", "Diff %", "Status", "Severity", "Notes"]
            st.dataframe(disp, use_container_width=True, height=260)

        # Mismatch alerts
        mismatches = pos_recon[pos_recon["status"] == "MISMATCH"]
        if len(mismatches) > 0:
            st.markdown("#### 🚨 Active Alerts")
            for _, row in mismatches.iterrows():
                st.markdown(f"""<div class="alert-box">
                  ⚠️ <b>MISMATCH</b> — {row['asset_id']} | Account: {row['account_id']} |
                  TradFi: ${row['tradfi_value_usd']:,.2f} vs DeFi: ${row['defi_value_usd']:,.2f} |
                  Diff: ${row['difference_usd']:,.2f} ({row['difference_pct']:.2f}%)
                </div>""", unsafe_allow_html=True)
        else:
            st.markdown('<div class="info-box">✅ No active position mismatches detected.</div>', unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("#### Valuation / Price Checks")
    if len(val_recon) > 0:
        vd = val_recon[["recon_id","asset_id","check_type","expected_price","actual_price","difference","status","severity"]].copy()
        vd.columns = ["ID", "Asset", "Check Type", "Expected", "Actual", "Difference", "Status", "Severity"]
        st.dataframe(vd, use_container_width=True, height=200)


# ═══════════════════════════════════════════════════════════
# PAGE: AUDIT TRAIL
# ═══════════════════════════════════════════════════════════
elif page == "🔍 Audit Trail":
    st.markdown("## 🔍 Audit Trail & Data Lineage")
    st.caption("Immutable, append-only log of all data ingestion, transformation, reconciliation, and disclosure events")

    event_types = ["All Events"] + sorted(audit_log["event_type"].unique().tolist())
    col1, col2 = st.columns([2, 1])
    with col1:
        sel_et = st.selectbox("Filter by Event Type", event_types)
    with col2:
        st.markdown(f"**{len(audit_log)} events** in audit log")

    log = audit_log.copy()
    if sel_et != "All Events":
        log = log[log["event_type"] == sel_et]

    # Event type summary chart
    et_counts = audit_log["event_type"].value_counts().reset_index()
    et_counts.columns = ["Event Type", "Count"]
    fig = px.bar(et_counts, x="Event Type", y="Count",
                 color="Count", color_continuous_scale=["#1a3a6c","#4a9eff"],
                 text_auto=True)
    fig.update_coloraxes(showscale=False)
    fig.update_layout(height=220, title="Event Type Distribution")
    dark_fig(fig)
    st.plotly_chart(fig, use_container_width=True)

    # Timeline
    st.markdown("#### 📋 Event Log")
    status_icons = {"SUCCESS": "✅", "WARNING": "⚠️", "ALERT": "🚨", "FAILED": "❌"}
    for _, row in log.iterrows():
        icon = status_icons.get(row["status"], "ℹ️")
        bg = "#1b2d1b" if row["status"] == "SUCCESS" else "#2d1b1b" if row["status"] in ["ALERT","FAILED"] else "#2d2a1b"
        border = "#14532d" if row["status"] == "SUCCESS" else "#7f1d1d" if row["status"] in ["ALERT","FAILED"] else "#78350f"
        st.markdown(f"""
        <div style="background:{bg};border:1px solid {border};border-radius:8px;padding:12px 16px;margin:5px 0;font-size:13px;font-family:monospace">
          {icon} <b style="color:#c8d8f0">[{row['event_type']}]</b>
          <span style="color:#8899bb"> — {row['description']}</span>
          <br/>
          <span style="color:#4a9eff">Source:</span> <span style="color:#c8d8f0">{row['source']}</span>
          &nbsp;|&nbsp; <span style="color:#4a9eff">Records:</span> <span style="color:#c8d8f0">{row['records']}</span>
          &nbsp;|&nbsp; <span style="color:#4a9eff">Hash:</span> <code style="color:#fbbf24">{row['data_hash']}</code>
          &nbsp;|&nbsp; <span style="color:#4a9eff">User:</span> <span style="color:#c8d8f0">{row['user']}</span>
        </div>""", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("#### Data Lineage Chain")
    lineage_steps = [
        ("1", "Raw Ingestion", "Source data received; SHA-256 hash computed and stored", "#4a9eff"),
        ("2", "CDM Transform", "Raw fields mapped to Canonical Data Model schema", "#10b981"),
        ("3", "Reconciliation", "Cross-source validation performed; exceptions flagged", "#f59e0b"),
        ("4", "Disclosure Snapshot", "Portfolio snapshot hashed and logged for audit", "#8b5cf6"),
    ]
    cols = st.columns(4)
    for (step, title, desc, color), col in zip(lineage_steps, cols):
        with col:
            st.markdown(f"""
            <div style="background:#1a2236;border:2px solid {color};border-radius:12px;padding:16px;text-align:center">
              <div style="background:{color};color:white;border-radius:50%;width:32px;height:32px;
                          display:inline-flex;align-items:center;justify-content:center;
                          font-weight:700;font-size:16px;margin-bottom:10px">{step}</div>
              <div style="color:#e8f0fe;font-weight:700;font-size:14px;margin-bottom:6px">{title}</div>
              <div style="color:#8899bb;font-size:12px">{desc}</div>
            </div>""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════
# PAGE: TRANSACTIONS
# ═══════════════════════════════════════════════════════════
elif page == "📋 Transactions":
    st.markdown("## 📋 Transaction History")

    tab1, tab2 = st.tabs(["🏦 TradFi Transactions", "🔗 DeFi Transactions"])

    with tab1:
        st.markdown(f"**{len(tradfi_tx)} TradFi transactions** over last 90 days")
        tx_types = ["All"] + sorted(tradfi_tx["tx_type"].unique().tolist())
        sel_tt = st.selectbox("Transaction Type", tx_types, key="tt_type")
        ttx = tradfi_tx.copy()
        if sel_tt != "All":
            ttx = ttx[ttx["tx_type"] == sel_tt]

        # Volume chart
        ttx_daily = tradfi_tx.groupby(["date","tx_type"])["amount"].sum().reset_index()
        fig = px.bar(ttx_daily, x="date", y="amount", color="tx_type",
                     color_discrete_sequence=CHART_COLORS,
                     labels={"amount": "Transaction Amount", "date": "Date"},
                     title="Daily Transaction Volume — TradFi")
        fig.update_layout(height=280)
        dark_fig(fig)
        st.plotly_chart(fig, use_container_width=True)

        disp = ttx[["tx_id","date","account_id","asset_id","asset_name","tx_type","quantity","price","amount","currency","status"]].tail(200).copy()
        disp["amount"] = disp["amount"].map(lambda x: f"{x:,.2f}")
        disp["price"]  = disp["price"].map(lambda x: f"{x:,.2f}")
        disp.columns   = ["TX ID","Date","Account","Asset ID","Asset","Type","Qty","Price","Amount","CCY","Status"]
        st.dataframe(disp, use_container_width=True, height=380)

    with tab2:
        st.markdown(f"**{len(defi_tx)} DeFi transactions** over last 90 days")
        dtx_daily = defi_tx.groupby(["date","tx_type"])["amount_usd"].sum().reset_index()
        fig2 = px.bar(dtx_daily, x="date", y="amount_usd", color="tx_type",
                      color_discrete_sequence=CHART_COLORS,
                      labels={"amount_usd": "USD Value", "date": "Date"},
                      title="Daily Transaction Volume — DeFi")
        fig2.update_layout(height=280)
        dark_fig(fig2)
        st.plotly_chart(fig2, use_container_width=True)

        disp2 = defi_tx[["tx_id","date","account_id","asset_id","chain","tx_type","quantity","amount_usd","gas_fee_usd","status","tx_hash"]].tail(200).copy()
        disp2["amount_usd"] = disp2["amount_usd"].map(lambda x: f"${x:,.2f}")
        disp2["gas_fee_usd"]= disp2["gas_fee_usd"].map(lambda x: f"${x:,.2f}")
        disp2["tx_hash"]    = disp2["tx_hash"].str[:18] + "..."
        disp2.columns = ["TX ID","Date","Account","Token","Chain","Type","Qty","Amount USD","Gas Fee","Status","TX Hash"]
        st.dataframe(disp2, use_container_width=True, height=380)

# ─────────────────────────────────────────────
# FOOTER
# ─────────────────────────────────────────────
st.markdown("---")
st.markdown("""
<div style="text-align:center;color:#556677;font-size:12px;padding:10px 0">
  Broadridge Financial Solutions &nbsp;|&nbsp; Project Drona Capstone 2025 &nbsp;|&nbsp;
  Unified TradFi &amp; DeFi Portfolio Disclosure Dashboard &nbsp;|&nbsp;
  For demonstration purposes only — synthetic data
</div>
""", unsafe_allow_html=True)
