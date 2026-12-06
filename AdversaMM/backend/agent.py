from dataclasses import dataclass
import math

@dataclass
class Quote:
    bid: float
    ask: float
    bid_size: int
    ask_size: int
    half_spread_bps: float
    reservation_price: float
    toxic_score: float

class MarketMakingAgent:
    """
    Inventory-aware Avellaneda-Stoikov-inspired quoting heuristic.
    This is a transparent simulation strategy, not a calibrated production model.
    """
    def __init__(self, config):
        self.cfg = config
        self.recent_flow = []
        self.max_flow_window = 30
        self.last_mid = None
        self.last_mid_returns = []

    def observe(self, mid, order_side):
        # Only observable market data is used; hidden simulator labels are never passed in.
        self.recent_flow.append(int(order_side))
        self.recent_flow = self.recent_flow[-self.max_flow_window:]
        if self.last_mid and self.last_mid > 0:
            self.last_mid_returns.append(mid / self.last_mid - 1)
            self.last_mid_returns = self.last_mid_returns[-50:]
        self.last_mid = mid

    def toxicity_score(self):
        if not self.recent_flow:
            return 0.0
        directional = [x for x in self.recent_flow if x != 0]
        if not directional:
            return 0.0
        # Observable rolling order-flow imbalance proxy; production systems should
        # calibrate this against realized post-trade markouts and order-book features.
        imbalance = abs(sum(directional)) / len(directional)
        activity = min(1.0, len(directional) / self.max_flow_window)
        return min(1.0, imbalance * activity)

    def make_quote(self, mid, inventory):
        c = self.cfg
        inv_ratio = max(-1.0, min(1.0, inventory / c.max_inventory))
        toxicity = self.toxicity_score()
        half_bps = c.base_half_spread_bps * (1 + 2.5 * toxicity)
        half_bps = min(c.max_half_spread_bps, max(c.min_half_spread_bps, half_bps))
        # Positive inventory lowers reservation price, encouraging sells and discouraging buys.
        skew_bps = inv_ratio * c.inventory_skew_bps_per_unit * c.max_inventory
        reservation = mid * (1 - skew_bps / 10000.0)
        half = mid * half_bps / 10000.0
        bid = reservation - half
        ask = reservation + half
        # Clip displayed size to remaining capacity so a single fill cannot breach the cap.
        bid_size = max(0, min(c.quote_size, c.max_inventory - inventory))
        ask_size = max(0, min(c.quote_size, c.max_inventory + inventory))
        # Reduce the side that would worsen an already-large position.
        if inv_ratio > 0.7:
            bid_size = min(bid_size, c.quote_size // 2)
        elif inv_ratio < -0.7:
            ask_size = min(ask_size, c.quote_size // 2)
        tick = c.tick_size
        bid = math.floor(bid / tick) * tick
        ask = math.ceil(ask / tick) * tick
        if ask <= bid:
            ask = bid + tick
        return Quote(round(bid, 6), round(ask, 6), bid_size, ask_size,
                     half_bps, reservation, toxicity)
