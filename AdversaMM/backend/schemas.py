from pydantic import BaseModel, Field

class SimulationRequest(BaseModel):
    n_steps: int = Field(1500, ge=10, le=100000)
    initial_mid: float = Field(100.0, gt=0)
    quote_size: int = Field(5, ge=1, le=1000)
    max_inventory: int = Field(100, ge=1, le=100000)
    base_half_spread_bps: float = Field(8.0, gt=0, le=500)
    volatility: float = Field(0.0008, gt=0, le=0.1)
    informed_flow_probability: float = Field(0.12, ge=0, le=1)
    informed_signal_strength: float = Field(0.0018, gt=0, le=0.1)
    fee_bps: float = Field(0.5, ge=0, le=100)
    random_seed: int = 7
