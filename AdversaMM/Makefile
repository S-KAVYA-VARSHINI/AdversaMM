.PHONY: run test api ui
run:
	python -c "from backend.config import SimConfig; from backend.engine import run_simulation; import json; r=run_simulation(SimConfig()); r['history'].to_csv('data/sample_history.csv', index=False); open('data/sample_metrics.json','w').write(json.dumps(r['metrics'], indent=2)); print(json.dumps(r['metrics'], indent=2))"
test:
	pytest -q
api:
	uvicorn backend.api:app --host 0.0.0.0 --port 8000
ui:
	streamlit run frontend/app.py
