from typing import Dict

def translate_to_ui(sim_results: Dict, score_results: Dict) -> Dict:
    """
    Translates raw simulation data into human-readable dashboard text.
    Target audience: First-time business owners.
    """
    
    score = score_results['resilience_score']
    survival = sim_results['survival_probability']
    
    # 1. One sentence summary
    if score >= 70:
        summary = f"Your business shows strong financial resilience with a {survival:.0%} survival probability over the next year."
    elif score >= 40:
        summary = f"Your financial resilience is moderate; while operations are stable, some volatility risks are present."
    else:
        summary = f"Current projections suggest high sensitivity to cash flow disruptions in the coming year."

    # 2. One warning
    if survival < 0.60:
        warning = "Caution: A potential liquidity tipping point exists if revenue drops below recent averages for more than two months."
    elif sim_results['risk_metrics']['cash_variance'] > 1e6: # Arbitrary high variance
        warning = "Note: High cash flow volatility could lead to unexpected short-term liquidity gaps."
    else:
        warning = "No immediate structural tipping points identified based on current parameters."

    # 3. One optimistic insight
    if score > 80:
        optimistic = "Your current cash buffer provides a significant safety net, allowing for strategic growth despite market noise."
    else:
        optimistic = "Steady expense management is currently your strongest protector against external market shocks."

    return {
        "status_label": score_results['status'],
        "headline_summary": summary,
        "critical_warning": warning,
        "growth_insight": optimistic,
        "tone": "Calm, Professional"
    }
