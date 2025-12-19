import numpy as np
from resilience_simulator import ResilienceSimulator
from parameter_estimation import estimate_from_summary
from resilience_score import calculate_resilience_score
from stress_testing import StressTester
from insights import generate_insights
from benchmarking import compare_to_peers
from ui_bridge import translate_to_ui
import json

def run_demo():
    print("--- Starting Financial Resilience Forecasting Demo ---")

    # 1. Setup Parameters (Method of Moments)
    # Scenario: A small cafe with $10k initial cash.
    # Mean Revenue: $15k, Std: $3k
    # Mean Expenses: $13k, Std: $1k
    initial_cash = 10000
    rev_config = estimate_from_summary(15000, 3000, 'lognormal')
    exp_config = estimate_from_summary(13000, 1000, 'gamma')

    # 2. Run Simulation
    sim = ResilienceSimulator(n_simulations=100, horizon_months=12)
    results = sim.simulate(
        initial_cash, 
        rev_config['parameters'], 
        exp_config['parameters'],
        rev_config['best_distribution'],
        exp_config['best_distribution']
    )

    # 3. Calculate Resilience Score
    score = calculate_resilience_score(
        results['survival_probability'],
        results['risk_metrics']['cash_variance'],
        results['risk_metrics']['cvar_10'],
        initial_cash,
        3000/15000 # vol ratio
    )

    # 4. Run Stress Tests
    tester = StressTester(sim)
    stress_results = tester.run_stress_tests(
        initial_cash,
        rev_config['parameters'],
        exp_config['parameters'],
        rev_config['best_distribution'],
        exp_config['best_distribution']
    )

    # 5. Generate Insights & Benchmarks
    insights = generate_insights(results, stress_results, score)
    benchmarks = compare_to_peers(results['survival_probability'], 0.1)

    # 6. UI Translation
    ui_report = translate_to_ui(results, score)

    # Output Summary
    print(f"Overall Resilience Score: {score['resilience_score']} ({score['status']})")
    print(f"Survival Probability: {results['survival_probability']:.2%}")
    print(f"Peer Comparison: {benchmarks['peer_category']}")
    print(f"\nDashboard Lead: {ui_report['headline_summary']}")
    print(f"Critical Warning: {ui_report['critical_warning']}")
    
    # Save a full sample report
    report = {
        "simulation": results,
        "scoring": score,
        "stress_tests": stress_results,
        "insights": insights,
        "benchmarking": benchmarks,
        "ui_report": ui_report
    }
    with open('sample_report.json', 'w') as f:
        json.dump(report, f, indent=4)
    
    print("\n--- Demo Complete. Full report saved to 'sample_report.json' ---")

if __name__ == "__main__":
    run_demo()
