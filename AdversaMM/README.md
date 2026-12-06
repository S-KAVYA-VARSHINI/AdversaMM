# AdversaMM — Adversarial Market-Making Agent

A reproducible, synthetic market-making research project for Yubi Engineering Campus Challenge, Problem 3.

## What it demonstrates

- Two-sided bid/ask quoting around a reservation price.
- Inventory-aware quote skew and hard inventory limits.
- Adaptive spread widening when the simulated flow becomes more toxic.
- Synthetic informed and uninformed order flow.
- Execution, cash, inventory, mark-to-market P&L, fees, drawdown and post-fill markouts.
- FastAPI backend and Streamlit dashboard.
- Automated tests for quote validity, inventory controls and reproducibility.

> Research/educational simulator only. It does not connect to a broker or exchange, and it does not establish that the strategy is profitable. The simulator exposes the informed-flow label to the agent's toxicity estimator as a simplifying benchmark signal; a production agent must infer toxicity from observable market data and post-trade markouts.

## Repository layout

```text
AdversaMM/
├── backend/
│   ├── agent.py
│   ├── api.py
│   ├── config.py
│   ├── engine.py
│   ├── market.py
│   └── schemas.py
├── frontend/app.py
├── notebooks/AdversaMM_Colab_Backend.ipynb
├── tests/
├── requirements.txt
├── Dockerfile
├── SUBMISSION.md
└── README.md
```

## Run locally

Python 3.10+ recommended.

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn backend.api:app --host 0.0.0.0 --port 8000
```

In another terminal:

```bash
streamlit run frontend/app.py
```

Open `http://localhost:8501`. The default backend URL is `http://127.0.0.1:8000`.

FastAPI docs: `http://localhost:8000/docs`.

## Google Colab backend + Streamlit frontend

1. Upload this ZIP to Google Drive or Colab and extract it.
2. Open `notebooks/AdversaMM_Colab_Backend.ipynb` in Colab.
3. Run the notebook cells in order. It installs pinned dependencies, starts FastAPI, launches a temporary Cloudflare quick tunnel and prints a public HTTPS URL.
4. Copy that URL into the **Backend API URL** field in Streamlit.
5. Run the Streamlit frontend locally or deploy the `frontend/` app to Streamlit Community Cloud. For Community Cloud, set the app entrypoint to `frontend/app.py`, use the repository root as the working directory, and include `requirements.txt` at the root.

The Colab runtime must remain active while the dashboard is using its backend. Cloudflare quick-tunnel URLs are temporary and change when restarted. Do not put private API keys or personal data into the demo.

## One-command execution

The required end-to-end local command is:

```bash
make run
```

It runs a deterministic sample simulation and writes `data/sample_history.csv` and `data/sample_metrics.json`. Install dependencies first with `pip install -r requirements.txt`.

## Tests

```bash
python -m pytest -q
```

## Simulation model

At each time step, the market simulator updates a latent fundamental and mid-price, then generates a buyer- or seller-initiated market order. The agent computes:

- `inventory_ratio = inventory / max_inventory`
- `reservation_price = mid × (1 − inventory_skew / 10,000)`
- `half_spread = mid × adaptive_half_spread_bps / 10,000`
- `bid = reservation_price − half_spread`
- `ask = reservation_price + half_spread`

The quote is rounded to the configured tick. The side that increases an already-limit inventory is disabled. The spread widens as the toxicity score rises.

## Important interpretation

A positive simulated P&L is not proof of a profitable live strategy. Results depend on the synthetic order-flow assumptions, fill model, fees and random seed. A serious extension should estimate toxicity only from observable features, add queue position/partial fills, latency, order cancellation, market impact, calibration on historical order-book data and walk-forward evaluation.
