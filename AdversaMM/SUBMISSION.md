
## 1. Problem Definition
Design an automated two-sided market-making agent that posts bid and ask quotes, manages inventory exposure and adapts to adverse selection caused by informed or toxic order flow. The system is evaluated in a synthetic market simulation; it is not connected to a live venue.

## 2. Solution Approach with Use Case
A market simulator generates a mid-price and buyer-/seller-initiated market orders. The agent observes the market state, calculates an inventory-adjusted reservation price, widens its spread when the toxicity estimate increases, and submits bid/ask quotes. The execution engine matches marketable flow against quotes, updates cash and inventory, deducts fees and marks the position to market. A Streamlit dashboard exposes experiment controls and plots.

Trade-off: a transparent heuristic is preferred over an opaque reinforcement-learning policy so that quote behavior, inventory controls and failure cases can be explained and tested. The synthetic environment enables repeatable adversarial scenarios but does not represent all exchange microstructure effects.

## 3. User Interface Design
The Streamlit interface configures simulation length, spread, volatility, quote size, inventory cap, informed-flow probability, signal strength, fee and random seed. It displays P&L, fills, inventory, drawdown, toxicity and spread charts, and provides CSV/JSON downloads.

## 4. System Architecture & Technical Approach
The Python backend is separated into market simulation, agent, execution/metrics engine, request schemas and FastAPI service. NumPy provides seeded random generation; Pandas stores time-series output; FastAPI exposes `/health` and `/simulate`. The reservation-price heuristic is:
`r = mid × (1 − inventory_skew_bps / 10,000)`.
The quote half-width is `h = mid × adaptive_half_spread_bps / 10,000`; bid=`r−h`, ask=`r+h`. Inventory skew shifts quotes to encourage trades that reduce exposure. The spread widens with the rolling toxicity score. Tick rounding and quote-size controls are applied before execution.

## 5. Invariants, Concurrency & Edge Conditions
Tests verify bid < ask, positive quotes, deterministic results for a fixed seed, and inventory bounds. At the hard inventory limit, the risk-increasing quote side is disabled. Request validation bounds simulation parameters. The current simulation is single-process and sequential; it does not claim production concurrency guarantees. Stress cases include elevated informed-flow probability, volatility, fees and inventory pressure.

## 6. Empirical Benchmarks & Performance Metrics
The API returns final marked-to-market P&L, fill count, final and maximum absolute inventory, drawdown, average spread, toxicity, five-step adverse markout, gross spread capture and fees. A fixed-seed local run (`SimConfig()` defaults, 1,500 steps, seed 7) produced: final marked-to-market P&L 201.96 simulator currency units; 1,080 fills; final inventory -37; maximum absolute inventory 61 (configured limit 100); maximum peak-to-trough drawdown -89.30; mean half-spread 10.22 bps; mean toxicity score 0.111; gross spread capture 332.30; fees 15.56. These are one synthetic run, not evidence of live profitability. Environment: Python runtime used for this verification, NumPy/Pandas installed in the execution environment; pinned dependency versions are in `requirements.txt`. Re-run the benchmark in the target environment before reporting results.

## 7. Trade-Off Analysis & Scalability Limits
The sequential Python simulator favors clarity and deterministic replay over maximum throughput. At 10× event volume, profiling should identify the market-step and DataFrame-row construction costs; remediation includes vectorized market generation, typed arrays/columnar buffers, batched API output and asynchronous job execution. A live system would additionally require order-book state, queue priority, cancel/replace logic, network latency, risk gateway, durable event logs and exchange-specific adapters.

## 8. AI Assistance Audit Log
AI assistance: [List the actual AI tools used, including ChatGPT if applicable]. Review and test every generated suggestion before submission. Example issue to investigate and document if encountered: a naive inventory-skew implementation may shift both quote prices in the wrong direction, increasing rather than reducing inventory. Diagnose by testing long and short inventory states; fix the sign so long inventory lowers the reservation price and short inventory raises it. Only claim this as an encountered defect if it occurred during your own development and verification.
