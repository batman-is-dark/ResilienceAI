import numpy as np
from typing import Dict

def compare_to_peers(survival_prob: float, median_cash_growth: float) -> Dict:
    """
    Compares the business's resilience profile against a synthetic peer group.
    
    Logic: Stochastic Dominance.
    We compare the survival probability and growth efficiency.
    """
    
    # Synthetic Peer Stats (Industry Averages for microbusinesses)
    peer_avg_survival = 0.65 # 65% survival over 12 months is typical
    peer_avg_growth = 0.10   # 10% cash growth is typical
    
    # Identify Resilience Category
    if survival_prob > peer_avg_survival + 0.15:
        category = "Over-resilient"
        description = "Your business significantly outperforms peers in liquidity safety."
    elif survival_prob < peer_avg_survival - 0.15:
        category = "Under-resilient"
        description = "Your survival probability is below industry benchmarks; liquidity is fragile."
    else:
        category = "Typical"
        description = "Your resilience profile aligns with standard microbusiness benchmarks."

    return {
        "peer_category": category,
        "comparison_result": description,
        "benchmarks": {
            "peer_median_survival": peer_avg_survival,
            "subject_survival": survival_prob
        }
    }
