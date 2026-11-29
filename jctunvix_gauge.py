"""
JCTUNVIX Gauge - Japan Carry Trade Unwind Proximity Score
Shareable Streamlit Cloud version.
"""

import streamlit as st
import yfinance as yf
import plotly.graph_objects as go
from datetime import datetime

st.set_page_config(
    page_title="Edit_Guy's JCTUNVIX Gauge",
    page_icon="📊",
    layout="centered",
    initial_sidebar_state="expanded"
)

# Dark theme CSS
st.markdown("""
<style>
    .stApp { background-color: #0e1117; color: #fafafa; }
    .big-font { font-size: 26px !important; font-weight: bold; }
    .stMetric { background-color: #1a1c23; padding: 10px; border-radius: 8px; }
    div.stButton > button:first-child {
        background-color: #1f77b4;
        color: white;
        border: none;
        font-weight: 600;
    }
    div.stButton > button:first-child:hover {
        background-color: #1565c0;
        color: white;
    }
</style>
""", unsafe_allow_html=True)

st.title("Edit_Guy's JCTUNVIX Gauge")
st.caption("Japan Carry Trade Unwind Proximity Gauge")

# Sidebar
with st.sidebar:
    st.header("Settings")
    if st.button("🔄 Refresh Data"):
        st.rerun()

    jp_yield_override = st.number_input(
        "Japan 10Y yield (%)",
        min_value=0.0, max_value=5.0, value=2.70, step=0.01,
        help="Update with latest JGB 10Y if you have a better source."
    )
    catalyst_score = st.slider(
        "Catalyst / Event risk",
        0, 100, 35,
        help="BOJ hike odds, US data surprises, intervention risk, risk-off tone."
    )

    st.markdown("---")
    st.markdown("**Weights**")
    w_rate = st.slider("Rate differential", 0, 50, 30)
    w_usdjpy = st.slider("USD/JPY", 0, 50, 30)
    w_vol = st.slider("VIX", 0, 50, 25)
    w_cat = st.slider("Catalyst", 0, 50, 15)

    total_w = w_rate + w_usdjpy + w_vol + w_cat or 1

def fetch_data():
    try:
        usdjpy = yf.Ticker("USDJPY=X").history(period="5d")
        usdjpy_price = usdjpy["Close"].iloc[-1] if not usdjpy.empty else 159.5
        usdjpy_prev = usdjpy["Close"].iloc[-2] if len(usdjpy) > 1 else usdjpy_price
        usdjpy_change = ((usdjpy_price - usdjpy_prev) / usdjpy_prev * 100) if usdjpy_prev else 0

        vix = yf.Ticker("^VIX").history(period="5d")
        vix_price = vix["Close"].iloc[-1] if not vix.empty else 23.0

        us10y = yf.Ticker("^TNX").history(period="5d")
        us10y_yield = us10y["Close"].iloc[-1] if not us10y.empty else 4.9

        return {
            "usdjpy": round(float(usdjpy_price), 2),
            "usdjpy_change": round(float(usdjpy_change), 2),
            "vix": round(float(vix_price), 2),
            "us10y": round(float(us10y_yield), 2),
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M UTC")
        }
    except Exception as e:
        st.warning(f"Data fetch issue: {e}. Using fallback values.")
        return {
            "usdjpy": 159.5, "usdjpy_change": 0.0,
            "vix": 23.0, "us10y": 4.9,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M UTC")
        }

def calculate_score(data, jp_yield, cat_score, weights):
    usdjpy = data["usdjpy"]
    us10y = data["us10y"]
    vix = data["vix"]
    change = data["usdjpy_change"]

    diff = us10y - jp_yield
    rate_score = max(0, min(100, (2.8 - diff) * 35))

    level_score = max(0, min(100, (162 - usdjpy) * 4.5))
    momentum_score = max(0, min(100, -change * 8))
    usdjpy_score = (level_score * 0.7) + (momentum_score * 0.3)

    vol_score = max(0, min(100, (vix - 14) * 3.2))

    total = (
        (weights["rate"] / 100) * rate_score +
        (weights["usdjpy"] / 100) * usdjpy_score +
        (weights["vol"] / 100) * vol_score +
        (weights["cat"] / 100) * cat_score
    )
    return round(total, 1), {
        "rate_score": round(rate_score, 1),
        "usdjpy_score": round(usdjpy_score, 1),
        "vol_score": round(vol_score, 1),
        "diff": round(diff, 2)
    }

# Main
data = fetch_data()
weights = {
    "rate": w_rate / total_w * 100,
    "usdjpy": w_usdjpy / total_w * 100,
    "vol": w_vol / total_w * 100,
    "cat": w_cat / total_w * 100
}
score, components = calculate_score(data, jp_yield_override, catalyst_score, weights)

# Gauge
fig = go.Figure(go.Indicator(
    mode="gauge+number+delta",
    value=score,
    title={"text": "Edit_Guy's JCTUNVIX", "font": {"size": 22, "color": "white"}},
    delta={"reference": 40, "increasing": {"color": "#ff4b4b"}, "decreasing": {"color": "#00cc96"}},
    gauge={
        "axis": {"range": [0, 100], "tickwidth": 1, "tickcolor": "white"},
        "bar": {"color": "#1f77b4"},
        "bgcolor": "rgba(0,0,0,0)",
        "borderwidth": 2,
        "bordercolor": "gray",
        "steps": [
            {"range": [0, 25], "color": "#00cc96"},
            {"range": [25, 45], "color": "#ffeb3b"},
            {"range": [45, 65], "color": "#ff9800"},
            {"range": [65, 85], "color": "#ff5722"},
            {"range": [85, 100], "color": "#f44336"}
        ],
        "threshold": {"line": {"color": "white", "width": 4}, "thickness": 0.75, "value": score}
    }
))

fig.update_layout(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font={"color": "white"},
    height=420,
    margin=dict(l=20, r=20, t=40, b=10)
)

st.plotly_chart(
    fig,
    use_container_width=True,
    config={
        "displayModeBar": True,
        "displaylogo": False,
        "modeBarButtonsToRemove": ["pan2d", "select2d", "lasso2d", "resetScale2d"]
    }
)

# Status
if score < 25:
    status = "🟢 Carry well supported — low unwind risk"
elif score < 45:
    status = "🟡 Normal / mild pressure"
elif score < 65:
    status = "🟠 Elevated — monitor for acceleration"
elif score < 85:
    status = "🔴 High risk of partial / accelerating unwind"
else:
    status = "🔴🔴 Severe — major historical unwind intensity"

st.markdown(f"<p class='big-font'>{status}</p>", unsafe_allow_html=True)
st.caption(f"Updated: {data['timestamp']}")

# Metrics
c1, c2, c3, c4 = st.columns(4)
c1.metric("USD/JPY", data["usdjpy"], f"{data['usdjpy_change']:+.2f}%")
c2.metric("US 10Y", f"{data['us10y']}%")
c3.metric("JP 10Y", f"{jp_yield_override}%")
c4.metric("VIX", data["vix"])

with st.expander("Component scores"):
    st.write(f"**Rate differential:** {components['rate_score']} (spread {components['diff']} pp)")
    st.write(f"**USD/JPY:** {components['usdjpy_score']}")
    st.write(f"**VIX:** {components['vol_score']}")
    st.write(f"**Catalyst:** {catalyst_score}")
    st.caption("Calibrated to 1998, 2008, and 2024 unwind episodes.")

st.markdown("---")

# Analysis button
st.subheader("Get full analysis")
if st.button("Ask JCTUNVIX Analyst bot", type="primary"):
    prompt = f"""Current JCTUNVIX reading request:
USD/JPY: {data['usdjpy']} ({data['usdjpy_change']:+.2f}%)
US 10Y: {data['us10y']}%
Japan 10Y (used): {jp_yield_override}%
VIX: {data['vix']}
Gauge score: {score}

Give me the full reading: zone, component breakdown, catalyst context, and how this compares to historical unwind setups (1998, 2008, 2024)."""
    st.code(prompt, language=None)
    st.info("Copy the prompt above and paste it into the **JCTUNVIX Analyst** bot in Grok for the full qualitative analysis and catalyst judgment.")

st.caption("The visual gauge runs here. The deeper analysis and catalyst interpretation lives in the JCTUNVIX Analyst bot.")

st.markdown("---")
st.caption("Data via Yahoo Finance. Japan 10Y is manual. Not investment advice.")
