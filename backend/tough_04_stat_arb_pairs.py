from typing import List, Dict, Any
import math

class PairsTradingBacktester:
    """Zero-Lookahead Cointegrated Pairs Trading Backtest Engine."""
    
    @staticmethod
    def calculate_rolling_zscore(spread: List[float], window: int = 20) -> List[float]:
        zscores = []
        for i in range(len(spread)):
            if i < window - 1:
                zscores.append(0.0)
                continue
            window_slice = spread[i - window + 1: i + 1]
            mean = sum(window_slice) / window
            variance = sum((x - mean) ** 2 for x in window_slice) / (window - 1)
            std = math.sqrt(max(1e-8, variance))
            z = (spread[i] - mean) / std
            zscores.append(z)
        return zscores

    def run_backtest(self, price_a: List[float], price_b: List[float], hedge_ratio: float = 1.0, entry_z: float = 2.0, exit_z: float = 0.5, window: int = 20) -> Dict[str, Any]:
        n = min(len(price_a), len(price_b))
        spread = [price_a[i] - hedge_ratio * price_b[i] for i in range(n)]
        zscores = self.calculate_rolling_zscore(spread, window)
        
        position = 0 # 0: flat, 1: long spread (long A, short B), -1: short spread
        trades = []
        pnl_series = [0.0]
        cumulative_pnl = 0.0
        
        for t in range(window, n):
            # Previous bar signal (zero lookahead)
            signal_z = zscores[t - 1]
            
            # Execute on bar t
            if position == 0:
                if signal_z <= -entry_z:
                    position = 1
                    trades.append({"bar": t, "action": "ENTER_LONG_SPREAD", "price_a": price_a[t], "price_b": price_b[t]})
                elif signal_z >= entry_z:
                    position = -1
                    trades.append({"bar": t, "action": "ENTER_SHORT_SPREAD", "price_a": price_a[t], "price_b": price_b[t]})
            elif position == 1:
                if signal_z >= -exit_z:
                    position = 0
                    trades.append({"bar": t, "action": "EXIT_LONG_SPREAD", "price_a": price_a[t], "price_b": price_b[t]})
            elif position == -1:
                if signal_z <= exit_z:
                    position = 0
                    trades.append({"bar": t, "action": "EXIT_SHORT_SPREAD", "price_a": price_a[t], "price_b": price_b[t]})
                    
            # Compute bar-to-bar PnL
            ret_a = price_a[t] - price_a[t - 1]
            ret_b = price_b[t] - price_b[t - 1]
            bar_pnl = position * (ret_a - hedge_ratio * ret_b)
            cumulative_pnl += bar_pnl
            pnl_series.append(cumulative_pnl)
            
        return {
            "total_trades": len(trades),
            "final_pnl": round(cumulative_pnl, 2),
            "trades": trades,
            "max_drawdown": round(min(pnl_series), 2) if pnl_series else 0.0
        }
