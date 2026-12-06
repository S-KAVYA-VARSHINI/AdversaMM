from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from .config import SimConfig
from .schemas import SimulationRequest
from .engine import run_simulation

app = FastAPI(title="AdversaMM API", version="1.0.0",
              description="Synthetic adversarial market-making simulator")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=False,
                   allow_methods=["*"], allow_headers=["*"])

@app.get("/")
def root():
    return {"service": "AdversaMM", "status": "ok", "docs": "/docs"}

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.post("/simulate")
def simulate(req: SimulationRequest):
    try:
        cfg = SimConfig(**req.model_dump())
        result = run_simulation(cfg)
        history = result["history"]
        return {
            "metrics": result["metrics"],
            "history": history.to_dict(orient="records"),
            "markouts": result["markouts"].fillna("").to_dict(orient="records")
        }
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))
