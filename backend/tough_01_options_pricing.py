import math
from typing import Dict, Any

class OptionsPricingEngine:
    """Black-Scholes-Merton Options Pricing & Finite-Difference Greeks Engine."""
    
    @staticmethod
    def _norm_cdf(x: float) -> float:
        return (1.0 + math.erf(x / math.sqrt(2.0))) / 2.0

    @staticmethod
    def _norm_pdf(x: float) -> float:
        return math.exp(-0.5 * x * x) / math.sqrt(2.0 * math.pi)

    def price_european(self, S: float, K: float, T: float, r: float, sigma: float, option_type: str = "call", q: float = 0.0) -> float:
        if T <= 0:
            return max(0.0, S - K) if option_type.lower() == "call" else max(0.0, K - S)
        if sigma <= 0:
            disc_fwd = S * math.exp(-q * T) - K * math.exp(-r * T)
            return max(0.0, disc_fwd) if option_type.lower() == "call" else max(0.0, -disc_fwd)
            
        d1 = (math.log(S / K) + (r - q + 0.5 * sigma * sigma) * T) / (sigma * math.sqrt(T))
        d2 = d1 - sigma * math.sqrt(T)
        
        if option_type.lower() == "call":
            price = S * math.exp(-q * T) * self._norm_cdf(d1) - K * math.exp(-r * T) * self._norm_cdf(d2)
        else:
            price = K * math.exp(-r * T) * self._norm_cdf(-d2) - S * math.exp(-q * T) * self._norm_cdf(-d1)
        return max(0.0, price)

    def calculate_greeks(self, S: float, K: float, T: float, r: float, sigma: float, option_type: str = "call", q: float = 0.0) -> Dict[str, float]:
        if T <= 0:
            return {"delta": 0.0, "gamma": 0.0, "vega": 0.0, "theta": 0.0, "rho": 0.0}
            
        d1 = (math.log(S / K) + (r - q + 0.5 * sigma * sigma) * T) / (sigma * math.sqrt(T))
        d2 = d1 - sigma * math.sqrt(T)
        pdf_d1 = self._norm_pdf(d1)
        sqrt_T = math.sqrt(T)
        
        # Analytical Greeks
        if option_type.lower() == "call":
            delta = math.exp(-q * T) * self._norm_cdf(d1)
            theta = (- (S * sigma * math.exp(-q * T) * pdf_d1) / (2.0 * sqrt_T)
                     - r * K * math.exp(-r * T) * self._norm_cdf(d2)
                     + q * S * math.exp(-q * T) * self._norm_cdf(d1))
            rho = K * T * math.exp(-r * T) * self._norm_cdf(d2)
        else:
            delta = -math.exp(-q * T) * self._norm_cdf(-d1)
            theta = (- (S * sigma * math.exp(-q * T) * pdf_d1) / (2.0 * sqrt_T)
                     + r * K * math.exp(-r * T) * self._norm_cdf(-d2)
                     - q * S * math.exp(-q * T) * self._norm_cdf(-d1))
            rho = -K * T * math.exp(-r * T) * self._norm_cdf(-d2)
            
        gamma = (math.exp(-q * T) * pdf_d1) / (S * sigma * sqrt_T)
        vega = S * math.exp(-q * T) * sqrt_T * pdf_d1
        
        # Finite-difference verification
        dS = S * 0.001
        p_up = self.price_european(S + dS, K, T, r, sigma, option_type, q)
        p_down = self.price_european(S - dS, K, T, r, sigma, option_type, q)
        fd_delta = (p_up - p_down) / (2.0 * dS)
        
        return {
            "price": round(self.price_european(S, K, T, r, sigma, option_type, q), 4),
            "delta": round(delta, 4),
            "fd_delta": round(fd_delta, 4),
            "gamma": round(gamma, 6),
            "vega": round(vega, 4),
            "theta": round(theta, 4),
            "rho": round(rho, 4)
        }
