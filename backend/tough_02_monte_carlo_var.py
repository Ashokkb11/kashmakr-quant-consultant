import math
import random
from typing import List, Dict, Any

class MonteCarloVaREngine:
    """Monte Carlo Portfolio Value at Risk (VaR) & Expected Shortfall (CVaR) with Singular Covariance Repair."""
    
    @staticmethod
    def repair_covariance_matrix(matrix: List[List[float]], min_eigenvalue: float = 1e-5) -> List[List[float]]:
        # For symmetric 2x2 matrix repair
        n = len(matrix)
        if n == 2:
            a, b = matrix[0][0], matrix[0][1]
            c, d = matrix[1][0], matrix[1][1]
            trace = a + d
            det = a * d - b * c
            disc = math.sqrt(max(0.0, trace * trace - 4.0 * det))
            l1 = (trace + disc) / 2.0
            l2 = (trace - disc) / 2.0
            if l1 < min_eigenvalue or l2 < min_eigenvalue:
                # Add diagonal shrinkage
                diag_add = max(min_eigenvalue - min(l1, l2), min_eigenvalue)
                return [
                    [matrix[0][0] + diag_add, matrix[0][1]],
                    [matrix[1][0], matrix[1][1] + diag_add]
                ]
        return [row[:] for row in matrix]

    def compute_var_cvar(self, portfolio_value: float, weights: List[float], mu: List[float], cov: List[List[float]], confidence: float = 0.95, horizon_days: int = 1, num_simulations: int = 10000) -> Dict[str, float]:
        repaired_cov = self.repair_covariance_matrix(cov)
        std0 = math.sqrt(max(1e-8, repaired_cov[0][0]))
        std1 = math.sqrt(max(1e-8, repaired_cov[1][1]))
        rho = repaired_cov[0][1] / (std0 * std1) if (std0 * std1) > 0 else 0.0
        rho = max(-0.9999, min(0.9999, rho))
        
        simulated_losses = []
        random.seed(42)
        
        for _ in range(num_simulations):
            z1 = random.gauss(0.0, 1.0)
            z2 = rho * z1 + math.sqrt(1.0 - rho * rho) * random.gauss(0.0, 1.0)
            
            r0 = mu[0] * (horizon_days / 252.0) + std0 * math.sqrt(horizon_days / 252.0) * z1
            r1 = mu[1] * (horizon_days / 252.0) + std1 * math.sqrt(horizon_days / 252.0) * z2
            
            port_ret = weights[0] * r0 + weights[1] * r1
            loss = -portfolio_value * port_ret
            simulated_losses.append(loss)
            
        simulated_losses.sort()
        var_idx = int(num_simulations * confidence)
        var_threshold = simulated_losses[var_idx]
        tail_losses = [l for l in simulated_losses if l >= var_threshold]
        cvar = sum(tail_losses) / len(tail_losses) if tail_losses else var_threshold
        
        return {
            "portfolio_value": portfolio_value,
            "confidence_level": confidence,
            "horizon_days": horizon_days,
            "var_95": round(max(0.0, var_threshold), 2),
            "cvar_95": round(max(0.0, cvar), 2)
        }
