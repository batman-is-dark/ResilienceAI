import numpy as np
from typing import Dict, List
from resilience_simulator import ResilienceSimulator

class StressTester:
    """
    Simulates adverse scenarios to test business fragility.
    """
    
    def __init__(self, simulator: ResilienceSimulator):
        self.simulator = simulator

    def run_stress_tests(self, initial_cash: float, rev_p: Dict, exp_p: Dict, rev_d: str, exp_d: str) -> Dict:
        """Runs three standard stress scenarios and ranks them by severity."""
        
        base_results = self.simulator.simulate(initial_cash, rev_p, exp_p, rev_d, exp_d)
        base_survival = base_results['survival_probability']

        scenarios = {
            "revenue_shock": self._test_revenue_shock(initial_cash, rev_p, exp_p, rev_d, exp_d),
            "expense_spike": self._test_expense_spike(initial_cash, rev_p, exp_p, rev_d, exp_d),
            "payment_lag": self._test_payment_lag(initial_cash, rev_p, exp_p, rev_d, exp_d)
        }

        # Rank scenarios by damage (Survival Prob Delta)
        ranked = sorted(
            [{ "name": k, "survival_prob": v, "delta": base_survival - v } for k, v in scenarios.items()],
            key=lambda x: x['delta'],
            reverse=True
        )

        most_fragile_to = ranked[0]['name'] if ranked[0]['delta'] > 0 else "None"

        return {
            "baseline_survival": base_survival,
            "scenario_results": scenarios,
            "ranking": ranked,
            "fragility_summary": f"The business is most fragile to: {most_fragile_to.replace('_', ' ').title()}"
        }

    def _test_revenue_shock(self, cash, rev_p, exp_p, rev_d, exp_d) -> float:
        """Scenario: -20% revenue for the first 3 months."""
        # Modified simulator call or internal logic
        # For simplicity in this logic, we perturbation the parameters
        p_shock = rev_p.copy()
        if rev_d == 'lognormal':
            # E[X] = exp(mu + 0.5*sigma^2). To drop E[X] by 20%, we adjust mu.
            p_shock['mu'] += np.log(0.8)
        elif rev_d == 'gamma':
            p_shock['scale'] *= 0.8
            
        res = self.simulator.simulate(cash, p_shock, exp_p, rev_d, exp_d)
        return res['survival_probability']

    def _test_expense_spike(self, cash, rev_p, exp_p, rev_d, exp_d) -> float:
        """Scenario: +15% sustained expenses."""
        p_spike = exp_p.copy()
        if exp_d == 'lognormal':
            p_spike['mu'] += np.log(1.15)
        elif exp_d == 'gamma':
            p_spike['scale'] *= 1.15
            
        res = self.simulator.simulate(cash, rev_p, p_spike, rev_d, exp_d)
        return res['survival_probability']

    def _test_payment_lag(self, cash, rev_p, exp_p, rev_d, exp_d) -> float:
        """Scenario: Cash inflow lag (reduced starting buffer effectively or delayed revenue)."""
        # We model this as a one-time 15% reduction in initial buffer at T=0
        # representing money 'stuck' in receivables.
        res = self.simulator.simulate(cash * 0.85, rev_p, exp_p, rev_d, exp_d)
        return res['survival_probability']

