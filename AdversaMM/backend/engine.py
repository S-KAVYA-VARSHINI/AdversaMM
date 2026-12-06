import numpy as np
import pandas as pd
from .market import MarketSimulator
from .agent import MarketMakingAgent

def run_simulation(config):
    config.validate()
    market = MarketSimulator(config)
    agent = MarketMakingAgent(config)
    cash = float(config.initial_cash)
    inventory = int(config.initial_inventory)
    rows = []
    previous_mid = config.initial_mid
    total_fills = 0
    buy_fills = sell_fills = 0
    gross_spread_capture = fees_paid = 0.0
    markouts = []

    for t in range(config.n_steps):
        state = market.step()
        mid = state["mid"]
        agent.observe(mid, state["order_side"])
        quote = agent.make_quote(mid, inventory)

        # Buyer-initiated flow can lift our ask; seller-initiated flow can hit our bid.
        side, size = state["order_side"], state["order_size"]
        fill_qty = 0
        fill_price = np.nan
        if side > 0 and quote.ask_size > 0 and size > 0:
            fill_qty = min(size, quote.ask_size)
            fill_price = quote.ask
            cash += fill_qty * fill_price
            inventory -= fill_qty
            sell_fills += 1
            gross_spread_capture += fill_qty * (fill_price - mid)
        elif side < 0 and quote.bid_size > 0 and size > 0:
            fill_qty = min(size, quote.bid_size)
            fill_price = quote.bid
            cash -= fill_qty * fill_price
            inventory += fill_qty
            buy_fills += 1
            gross_spread_capture += fill_qty * (mid - fill_price)

        if fill_qty:
            total_fills += 1
            fee = abs(fill_qty * fill_price) * config.fee_bps / 10000
            fees_paid += fee
            cash -= fee
            markouts.append({
                "step": t, "side": side, "qty": fill_qty, "fill_price": fill_price,
                "mid_at_fill": mid, "mid_after_5": np.nan
            })

        # Complete 5-step markout after future mid prices become available.
        for m in markouts:
            if np.isnan(m["mid_after_5"]) and t >= m["step"] + 5:
                m["mid_after_5"] = mid
        equity = cash + inventory * mid
        rows.append({
            "step": t, "mid": mid, "fundamental": state["fundamental"],
            "bid": quote.bid, "ask": quote.ask, "bid_size": quote.bid_size,
            "ask_size": quote.ask_size, "inventory": inventory, "cash": cash,
            "equity": equity, "pnl": equity - config.initial_cash -
                config.initial_inventory * config.initial_mid,
            "fill_qty": fill_qty, "fill_price": fill_price,
            "order_side": side, "order_size": size, "informed": state["informed"],
            "half_spread_bps": quote.half_spread_bps, "toxicity": quote.toxic_score
        })

    df = pd.DataFrame(rows)
    completed = [m for m in markouts if not np.isnan(m["mid_after_5"])]
    # Signed markout: positive means price moved against the liquidity provider.
    adverse = []
    for m in completed:
        signed_move = (m["mid_after_5"] - m["mid_at_fill"]) * (1 if m["side"] > 0 else -1)
        adverse.append(signed_move)
    returns = df["equity"].pct_change().replace([np.inf, -np.inf], np.nan).dropna()
    pnl = float(df["equity"].iloc[-1] - config.initial_cash -
                config.initial_inventory * config.initial_mid)
    peak = df["equity"].cummax()
    drawdown = (df["equity"] - peak)
    metrics = {
        "final_pnl": pnl,
        "total_fills": int(total_fills),
        "buy_fills": int(buy_fills),
        "sell_fills": int(sell_fills),
        "final_inventory": int(inventory),
        "max_abs_inventory": int(df["inventory"].abs().max()),
        "max_drawdown": float(drawdown.min()),
        "mean_half_spread_bps": float(df["half_spread_bps"].mean()),
        "mean_toxicity": float(df["toxicity"].mean()),
        "mean_5_step_adverse_markout": float(np.mean(adverse)) if adverse else 0.0,
        "gross_spread_capture": float(gross_spread_capture),
        "fees_paid": float(fees_paid),
        "steps": int(config.n_steps),
        "informed_flow_probability": float(config.informed_flow_probability),
    }
    return {"metrics": metrics, "history": df, "markouts": pd.DataFrame(markouts)}
