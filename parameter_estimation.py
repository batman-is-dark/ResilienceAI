import numpy as np
from scipy import stats
from typing import Dict, Tuple, List, Union

def estimate_parameters(data: np.ndarray) -> Dict:
    """
    Estimates parameters for Lognormal and Gamma distributions from data.
    Uses AIC to select the best fit.
    
    Args:
        data: A numpy array of historical/sampled monthly values.
    """
    # 1. Fit Lognormal
    # scipy's lognorm.fit returns (shape, loc, scale). 
    # For a standard lognormal where loc=0, scale = exp(mu) and shape = sigma.
    log_params = stats.lognorm.fit(data, floc=0)
    log_sigma = log_params[0]
    log_mu = np.log(log_params[2])
    log_aic = 2 * 3 - 2 * np.sum(stats.lognorm.logpdf(data, *log_params))

    # 2. Fit Gamma
    # stats.gamma.fit returns (a, loc, scale). a is shape, scale is scale.
    gamma_params = stats.gamma.fit(data, floc=0)
    gamma_shape = gamma_params[0]
    gamma_scale = gamma_params[2]
    gamma_aic = 2 * 3 - 2 * np.sum(stats.gamma.logpdf(data, *gamma_params))

    # Select best fit
    if log_aic < gamma_aic:
        best_dist = 'lognormal'
        best_params = {'mu': log_mu, 'sigma': log_sigma}
        best_aic = log_aic
    else:
        best_dist = 'gamma'
        best_params = {'shape': gamma_shape, 'scale': gamma_scale}
        best_aic = gamma_aic

    return {
        "best_distribution": best_dist,
        "parameters": best_params,
        "aic_scores": {
            "lognormal": log_aic,
            "gamma": gamma_aic
        },
        "interpretation": _generate_interpretation(best_dist, best_params, data)
    }

def estimate_from_summary(mean: float, std: float, dist_type: str = 'lognormal') -> Dict:
    """
    Estimates parameters using Method of Moments (MoM) when only mean and std are known.
    """
    if dist_type == 'lognormal':
        # MoM for Lognormal:
        # sigma^2 = ln(1 + (std/mean)^2)
        # mu = ln(mean) - 0.5 * sigma^2
        var = std**2
        sigma2 = np.log(1 + var / (mean**2))
        sigma = np.sqrt(sigma2)
        mu = np.log(mean) - 0.5 * sigma2
        params = {'mu': mu, 'sigma': sigma}
    elif dist_type == 'gamma':
        # MoM for Gamma:
        # mean = shape * scale
        # variance = shape * scale^2
        scale = (std**2) / mean
        shape = mean / scale
        params = {'shape': shape, 'scale': scale}
    else:
        raise ValueError("Unsupported distribution type for summary estimation.")

    return {
        "best_distribution": dist_type,
        "parameters": params,
        "interpretation": _generate_interpretation(dist_type, params, None, (mean, std))
    }

def _generate_interpretation(dist: str, params: Dict, data: np.ndarray = None, summary: Tuple = None) -> str:
    """Generates human-readable explanation of the distribution's risk profile."""
    if summary:
        mean, std = summary
    else:
        mean, std = np.mean(data), np.std(data)

    volatility_ratio = (std / mean) * 100
    
    if dist == 'lognormal':
        desc = (f"The business follows a Lognormal distribution, which often indicates 'fat-tailed' risk. "
                f"With a volatility of {volatility_ratio:.1f}%, there is a higher probability of extreme "
                f"positive spikes but also a sustained risk of sharp drops.")
    else:
        desc = (f"The business follows a Gamma distribution. This suggests a more stable but right-skewed "
                f"revenue/expense pattern. At {volatility_ratio:.1f}% volatility, the risk of extreme "
                f"outliers is present but more bounded than a lognormal process.")
    
    return desc
