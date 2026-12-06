import os
import requests
import pandas as pd
import streamlit as st
import plotly.express as px

st.set_page_config(page_title="AdversaMM | Market Making Lab", page_icon="📈",
                   layout="wide")
st.title("📈 AdversaMM — Adversarial Market-Making Lab")
st.caption("Inventory-aware quoting • Toxic-flow adaptation • Execution simulation")

with st.sidebar:
    st.header("Simulation controls")
    api_url = st.text_input("Backend API URL",
        value=os.getenv("ADVERSAMM_API_URL", "http://127.0.0.1:8000")).rstrip("/")
    n_steps = st.slider("Simulation steps", 100, 10000, 1500, 100)
    initial_mid = st.number_input("Initial mid-price", min_value=1.0, value=100.0)
    quote_size = st.slider("Quote size", 1, 25, 5)
    max_inventory = st.slider("Maximum inventory", 10, 500, 100, 10)
    spread = st.slider("Base half-spread (bps)", 2.0, 40.0, 8.0, 0.5)
    volatility = st.number_input("Per-step volatility", min_value=0.0001,
                                 max_value=0.02, value=0.0008, format="%.4f")
    informed = st.slider("Informed-flow probability", 0.0, 0.5, 0.12, 0.01)
    signal = st.slider("Informed signal strength", 0.0002, 0.01, 0.0018, 0.0001,
                       format="%.4f")
    fee = st.slider("Fee (bps)", 0.0, 5.0, 0.5, 0.1)
    seed = st.number_input("Random seed", min_value=0, value=7, step=1)
    run = st.button("Run simulation", type="primary", use_container_width=True)

st.info("Start the FastAPI backend first. In Colab, paste the Cloudflare tunnel URL here.")
if run:
    payload = {
        "n_steps": n_steps, "initial_mid": initial_mid, "quote_size": quote_size,
        "max_inventory": max_inventory, "base_half_spread_bps": spread,
        "volatility": volatility, "informed_flow_probability": informed,
        "informed_signal_strength": signal, "fee_bps": fee, "random_seed": int(seed)
    }
    try:
        with st.spinner("Simulating market and executions..."):
            response = requests.post(f"{api_url}/simulate", json=payload, timeout=120)
            response.raise_for_status()
            data = response.json()
        st.session_state["result"] = data
    except requests.RequestException as e:
        st.error(f"Backend request failed: {e}")

if "result" in st.session_state:
    result = st.session_state["result"]
    m = result["metrics"]
    st.subheader("Performance summary")
    cols = st.columns(5)
    cards = [
        ("Final P&L", f"{m['final_pnl']:.2f}"),
        ("Total fills", f"{m['total_fills']}"),
        ("Final inventory", f"{m['final_inventory']}"),
        ("Max drawdown", f"{m['max_drawdown']:.2f}"),
        ("Mean toxicity", f"{m['mean_toxicity']:.3f}")
    ]
    for col, (label, value) in zip(cols, cards):
        col.metric(label, value)
    hist = pd.DataFrame(result["history"])
    st.subheader("Market and quote evolution")
    price = hist.melt(id_vars="step", value_vars=["mid", "bid", "ask"],
                      var_name="series", value_name="price")
    st.plotly_chart(px.line(price, x="step", y="price", color="series",
                            title="Mid-price and agent quotes"), use_container_width=True)
    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(px.line(hist, x="step", y="inventory",
                                title="Inventory over time"), use_container_width=True)
    with c2:
        st.plotly_chart(px.line(hist, x="step", y="equity",
                                title="Marked-to-market equity"), use_container_width=True)
    c3, c4 = st.columns(2)
    with c3:
        st.plotly_chart(px.line(hist, x="step", y="toxicity",
                                title="Estimated toxic-flow score"), use_container_width=True)
    with c4:
        st.plotly_chart(px.line(hist, x="step", y="half_spread_bps",
                                title="Adaptive half-spread (bps)"), use_container_width=True)
    st.subheader("Detailed metrics")
    st.dataframe(pd.DataFrame([m]).T.rename(columns={0: "value"}), use_container_width=True)
    st.download_button("Download simulation history (CSV)",
        hist.to_csv(index=False).encode("utf-8"), "adversamm_history.csv", "text/csv")
    st.download_button("Download metrics (JSON)",
        __import__("json").dumps(m, indent=2), "adversamm_metrics.json", "application/json")
    with st.expander("View raw simulation data"):
        st.dataframe(hist, use_container_width=True)
else:
    st.write("Configure the experiment in the sidebar and click **Run simulation**.")
