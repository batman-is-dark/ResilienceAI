import numpy as np
from scipy import stats
from typing import Dict, List, Tuple, Optional

class ResilienceSimulator:
    """
    Core Monte Carlo engine for microbusiness financial resilience forecasting.
    Models monthly revenue and expenses as stochastic processes to predict cash flow survival.
    """

    def __init__(self, n_simulations: int = 10000, horizon_months: int = 12):
        self.n_simulations = n_simulations
        self.horizon_months = horizon_months

    def simulate(self, 
                 initial_cash: float,
                 revenue_params: Dict, 
                 expense_params: Dict,
                 revenue_dist: str = 'lognormal',
                 expense_dist: str = 'gamma') -> Dict:
        """
        Runs the Monte Carlo simulation to project cash flow survival.
        
        Args:
            initial_cash: Starting liquidity available to the business.
            revenue_params: Dict containing distribution parameters (e.g., {'mu': 10.0, 'sigma': 0.2} for lognormal).
            expense_params: Dict containing distribution parameters (e.g., {'shape': 2.0, 'scale': 500}).
            revenue_dist: Stochastic process for revenue ('lognormal' or 'gamma').
            expense_dist: Stochastic process for expenses ('lognormal' or 'gamma').
        """
        
        # 1. Initialize cash trajectories: (n_simulations, horizon_months + 1)
        # We start at T=0 with initial_cash.
        cash_paths = np.zeros((self.n_simulations, self.horizon_months + 1))
        cash_paths[:, 0] = initial_cash

        # 2. Generate stochastic realizations for the entire horizon
        # This models the uncertainty in monthly operations.
        rev_paths = self._generate_paths(revenue_params, revenue_dist)
        exp_paths = self._generate_paths(expense_params, expense_dist)

        # 3. Path Evolution Logistics
        # Cash(t) = Cash(t-1) + Revenue(t) - Expenses(t)
        # This recursive relation tracks the cumulative impact of shocks.
        for t in range(1, self.horizon_months + 1):
            cash_paths[:, t] = cash_paths[:, t-1] + rev_paths[:, t-1] - exp_paths[:, t-1]

        # 4. Failure Logic: Insolvency occurs if cash balance <= 0 at any point.
        # This is a 'first-passage time' problem in stochastic calculus.
        failed_mask = np.any(cash_paths <= 0, axis=1)
        
        # Calculate time-to-failure for those that failed
        # finding the first index where cash <= 0
        failure_indices = np.argmax(cash_paths <= 0, axis=1)
        actual_failure_times = failure_indices[failed_mask]

        # 5. Extract Analytics
        survival_prob = 1.0 - (np.sum(failed_mask) / self.n_simulations)
        
        # Representative trajectories for the dashboard
        median_traj = np.median(cash_paths, axis=0)
        p10_traj = np.percentile(cash_paths, 10, axis=0) # Downside (Bad) case
        p90_traj = np.percentile(cash_paths, 90, axis=0) # Upside (Good) case

        # time-to-failure statistics (conditional on failure)
        ttf_median = np.median(actual_failure_times) if len(actual_failure_times) > 0 else None

        # 6. Performance & Volatility Analysis
        # Determine the Conditional Value at Risk (CVaR) - expected loss in the worst 10% of cases
        # Here we apply it to final cash balance
        final_balances = cash_paths[:, -1]
        cvar_10 = np.mean(final_balances[final_balances <= np.percentile(final_balances, 10)])

        return {
            "survival_probability": float(survival_prob),
            "trajectories": {
                "median": median_traj.tolist(),
                "p10": p10_traj.tolist(),
                "p90": p90_traj.tolist(),
                "time": list(range(self.horizon_months + 1))
            },
            "failure_metrics": {
                "is_failed": bool(failed_mask.any()),
                "expected_time_to_failure": float(ttf_median) if ttf_median is not None else None,
                "failure_count": int(np.sum(failed_mask))
            },
            "risk_metrics": {
                "cvar_10": float(cvar_10),
                "cash_variance": float(np.var(cash_paths[:, -1]))
            }
        }

    def _generate_paths(self, params: Dict, dist_type: str) -> np.ndarray:
        """
        Generates stochastic paths based on probability distributions.
        Microbusinesses often face 'Fat-Tails' (Lognormal) or 'Right-Skew' (Gamma).
        """
        shape = (self.n_simulations, self.horizon_months)
        if dist_type == 'lognormal':
            # params must contain 'mu' (mean of log) and 'sigma' (std of log)
            return np.random.lognormal(params['mu'], params['sigma'], shape)
        elif dist_type == 'gamma':
            # params must contain 'shape' and 'scale'
            return np.random.gamma(params['shape'], params['scale'], shape)
        else:
            raise ValueError(f"Unsupported distribution: {dist_type}")
