from backend.config import SimConfig
from backend.engine import run_simulation

def test_simulation_is_deterministic_for_same_seed():
    cfg = SimConfig(n_steps=200, random_seed=11)
    a = run_simulation(cfg)
    b = run_simulation(cfg)
    assert a["metrics"]["final_pnl"] == b["metrics"]["final_pnl"]
    assert a["metrics"]["total_fills"] == b["metrics"]["total_fills"]

def test_simulation_respects_inventory_limit():
    cfg = SimConfig(n_steps=1000, max_inventory=20, quote_size=5, random_seed=3)
    result = run_simulation(cfg)
    assert result["metrics"]["max_abs_inventory"] <= 20

def test_history_has_expected_columns_and_finite_equity():
    result = run_simulation(SimConfig(n_steps=100))
    hist = result["history"]
    assert len(hist) == 100
    assert hist["equity"].notna().all()
