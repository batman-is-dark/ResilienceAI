import numpy as np
from typing import Dict

def calculate_resilience_score(
    survival_prob: float,
    cash_variance: float,
    cvar_10: float,
    initial_cash: float,
    revenue_volatility: float
) -> Dict:
    """
    Computes a Financial Resilience Score (0-100) based on multiple risk dimensions.
    
    Formula:
    50% Survival Probability
    25% Cash Buffer Stability (Normalized Variance)
    15% Downside risk (CVaR @ 10%)
    10% Revenue Volatility Penalty
    """
    
    # 1. Survival Probability (0 to 1) -> Score 0-50
    survival_score = survival_prob * 100
    
    # 2. Cash Buffer Stability (Normalized Variance)
    # Higher variance relative to initial cash is riskier.
    # We use a simple normalization: exp(-variance / initial_cash^2)
    # This maps variance to [0, 1], where 1 is stable (low variance)
    stability_factor = np.exp(-cash_variance / (initial_cash**2 + 1e-9))
    stability_score = stability_factor * 100
    
    # 3. Downside Risk (CVaR @ 10%)
    # If CVaR is positive and high, it's good. If negative or low, it's bad.
    # Normalize CVaR relative to initial cash.
    # Score 100 if CVaR >= initial_cash, Score 0 if CVaR <= 0.
    cvar_norm = np.clip(cvar_10 / initial_cash, 0, 1) if initial_cash > 0 else 0
    downside_score = cvar_norm * 100
    
    # 4. Revenue Volatility Penalty
    # Higher volatility (std/mean) reduces the score.
    # We penalize if volatility > 20%
    vol_penalty_factor = np.clip(1.0 - (revenue_volatility / 2.0), 0, 1) # Full penalty at 200% vol
    vol_score = vol_penalty_factor * 100

    # Weighted Sum
    total_score = (
        (survival_score * 0.50) +
        (stability_score * 0.25) +
        (downside_score * 0.15) +
        (vol_score * 0.10)
    )

    return {
        "resilience_score": round(float(total_score), 2),
        "breakdown": {
            "survival_contribution": round(float(survival_score * 0.50), 2),
            "stability_contribution": round(float(stability_score * 0.25), 2),
            "downside_risk_contribution": round(float(downside_score * 0.15), 2),
            "volatility_penalty_contribution": round(float(vol_score * 0.10), 2)
        },
        "status": _get_status_label(total_score)
    }

def _get_status_label(score: float) -> str:
    if score >= 80: return "Robust"
    if score >= 60: return "Stable"
    if score >= 40: return "Vulnerable"
    return "Fragile"
