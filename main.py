from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, List, Optional
import uvicorn

# Import our engine
from resilience_simulator import ResilienceSimulator
from parameter_estimation import estimate_from_summary
from resilience_score import calculate_resilience_score
from stress_testing import StressTester
from insights import generate_insights
from benchmarking import compare_to_peers
from ui_bridge import translate_to_ui

app = FastAPI(title="Financial Resilience API")

# Enable CORS for frontend development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class SimulationRequest(BaseModel):
    initial_cash: float
    rev_mean: float
    rev_std: float
    exp_mean: float
    exp_std: float

@app.post("/simulate")
async def run_simulation(req: SimulationRequest):
    try:
        # 1. Parameter Estimation
        rev_config = estimate_from_summary(req.rev_mean, req.rev_std, 'lognormal')
        exp_config = estimate_from_summary(req.exp_mean, req.exp_std, 'gamma')

        # 2. Run Main Simulation
        sim = ResilienceSimulator(n_simulations=5000, horizon_months=12)
        results = sim.simulate(
            req.initial_cash, 
            rev_config['parameters'], 
            exp_config['parameters'],
            rev_config['best_distribution'],
            exp_config['best_distribution']
        )

        # 3. Risk Scoring
        score = calculate_resilience_score(
            results['survival_probability'],
            results['risk_metrics']['cash_variance'],
            results['risk_metrics']['cvar_10'],
            req.initial_cash,
            req.rev_std / req.rev_mean if req.rev_mean != 0 else 0
        )

        # 4. Stress Testing
        tester = StressTester(sim)
        stress_results = tester.run_stress_tests(
            req.initial_cash,
            rev_config['parameters'],
            exp_config['parameters'],
            rev_config['best_distribution'],
            exp_config['best_distribution']
        )

        # 5. Insights & Benchmarks
        insights = generate_insights(results, stress_results, score)
        benchmarks = compare_to_peers(results['survival_probability'], 0.1)

        # 6. UI Specific synthesis
        ui_data = translate_to_ui(results, score)

        return {
            "simulation": results,
            "scoring": score,
            "stress_tests": stress_results,
            "insights": insights,
            "benchmarking": benchmarks,
            "ui": ui_data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
