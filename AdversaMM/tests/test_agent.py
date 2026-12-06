from backend.config import SimConfig
from backend.agent import MarketMakingAgent

def test_quotes_are_ordered_and_positive():
    cfg = SimConfig()
    agent = MarketMakingAgent(cfg)
    q = agent.make_quote(100.0, 0)
    assert q.bid > 0
    assert q.ask > q.bid
    assert q.bid_size >= 0 and q.ask_size >= 0

def test_inventory_skew_lowers_reservation_price_for_long_inventory():
    cfg = SimConfig()
    agent = MarketMakingAgent(cfg)
    flat = agent.make_quote(100.0, 0)
    long = agent.make_quote(100.0, 50)
    assert long.reservation_price < flat.reservation_price

def test_inventory_limit_disables_risk_increasing_side():
    cfg = SimConfig(max_inventory=20, quote_size=5)
    agent = MarketMakingAgent(cfg)
    long = agent.make_quote(100.0, 20)
    short = agent.make_quote(100.0, -20)
    assert long.bid_size == 0
    assert short.ask_size == 0
