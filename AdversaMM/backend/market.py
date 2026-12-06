import numpy as np

class MarketSimulator:
    """Synthetic market with random and informed order flow."""
    def __init__(self, config):
        self.cfg = config
        self.rng = np.random.default_rng(config.random_seed)
        self.fundamental = float(config.initial_mid)
        self.mid = float(config.initial_mid)
        self.last_direction = 0

    def step(self):
        informed = self.rng.random() < self.cfg.informed_flow_probability
        shock = self.rng.normal(0, self.cfg.volatility)
        if informed:
            direction = int(self.rng.choice([-1, 1]))
            self.fundamental *= (1 + direction * self.cfg.informed_signal_strength)
        else:
            direction = 0
        self.fundamental *= (1 + self.cfg.fundamental_drift + shock)
        micro_noise = self.rng.normal(0, self.cfg.volatility * 0.25)
        self.mid = max(self.cfg.tick_size, self.fundamental * (1 + micro_noise))
        if self.rng.random() < self.cfg.market_order_probability:
            if informed:
                side = direction
            else:
                # Background order flow is mildly mean-reverting to avoid a one-way tape.
                side = int(self.rng.choice([-1, 1]))
            size = int(self.rng.integers(1, self.cfg.quote_size + 1))
        else:
            side, size = 0, 0
        return {
            "mid": self.mid,
            "fundamental": self.fundamental,
            "order_side": side,  # +1 buyer-initiated, -1 seller-initiated
            "order_size": size,
            "informed": bool(informed),
        }
