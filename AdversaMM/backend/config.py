from dataclasses import dataclass

@dataclass
class SimConfig:
    n_steps: int = 1500
    initial_mid: float = 100.0
    initial_cash: float = 0.0
    initial_inventory: int = 0
    tick_size: float = 0.01
    base_half_spread_bps: float = 8.0
    min_half_spread_bps: float = 2.0
    max_half_spread_bps: float = 80.0
    quote_size: int = 5
    max_inventory: int = 100
    inventory_skew_bps_per_unit: float = 0.035
    volatility: float = 0.0008
    fundamental_drift: float = 0.0
    informed_flow_probability: float = 0.12
    informed_signal_strength: float = 0.0018
    market_order_probability: float = 0.72
    random_seed: int = 7
    latency_steps: int = 0
    fee_bps: float = 0.5

    def validate(self):
        if self.n_steps < 10:
            raise ValueError("n_steps must be at least 10")
        if self.initial_mid <= 0 or self.tick_size <= 0:
            raise ValueError("prices and tick_size must be positive")
        if self.quote_size < 1 or self.max_inventory < self.quote_size:
            raise ValueError("invalid quote_size/max_inventory")
        if not (0 <= self.informed_flow_probability <= 1):
            raise ValueError("informed_flow_probability must be in [0, 1]")
        if not (0 <= self.market_order_probability <= 1):
            raise ValueError("market_order_probability must be in [0, 1]")
