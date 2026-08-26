from typing import List, Dict, Any

class FundFeeDragEngine:
    """Institutional Private Equity / Hedge Fund 2/20 Fee Drag & High-Water Mark Clawback Engine."""
    
    def calculate_fees(self, initial_aum: float, returns: List[float], mgmt_fee_rate: float = 0.02, perf_fee_rate: float = 0.20, hurdle_rate: float = 0.05) -> Dict[str, Any]:
        aum = initial_aum
        hwm = initial_aum
        history = []
        total_mgmt_fees = 0.0
        total_perf_fees = 0.0
        
        for year, r in enumerate(returns, start=1):
            gross_aum = aum * (1.0 + r)
            mgmt_fee = gross_aum * mgmt_fee_rate
            net_before_perf = gross_aum - mgmt_fee
            
            perf_fee = 0.0
            hurdle_threshold = hwm * (1.0 + hurdle_rate)
            if net_before_perf > hurdle_threshold and net_before_perf > hwm:
                perf_eligible_gain = net_before_perf - hurdle_threshold
                perf_fee = perf_eligible_gain * perf_fee_rate
                
            net_ending_aum = net_before_perf - perf_fee
            if net_ending_aum > hwm:
                hwm = net_ending_aum
                
            total_mgmt_fees += mgmt_fee
            total_perf_fees += perf_fee
            aum = net_ending_aum
            
            history.append({
                "year": year,
                "gross_return": r,
                "ending_aum": round(net_ending_aum, 2),
                "management_fee": round(mgmt_fee, 2),
                "performance_fee": round(perf_fee, 2),
                "high_water_mark": round(hwm, 2)
            })
            
        total_fees = total_mgmt_fees + total_perf_fees
        net_irr = (aum / initial_aum) ** (1.0 / len(returns)) - 1.0 if returns else 0.0
        
        return {
            "initial_aum": initial_aum,
            "final_aum": round(aum, 2),
            "total_management_fees": round(total_mgmt_fees, 2),
            "total_performance_fees": round(total_perf_fees, 2),
            "total_fee_drag": round(total_fees, 2),
            "annualized_net_return": round(net_irr, 4),
            "annual_breakdown": history
        }
