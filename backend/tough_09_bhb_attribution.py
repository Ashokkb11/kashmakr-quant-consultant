from typing import List, Dict, Any

class BHBAttributionEngine:
    """Brinson-Hood-Beebower (BHB) Multi-Sector Portfolio Performance Attribution Engine."""
    
    def calculate_attribution(self, portfolio_sectors: List[Dict[str, Any]], benchmark_sectors: List[Dict[str, Any]]) -> Dict[str, Any]:
        p_map = {s["sector"]: s for s in portfolio_sectors}
        b_map = {s["sector"]: s for s in benchmark_sectors}
        
        all_sectors = sorted(list(set(p_map.keys()) | set(b_map.keys())))
        
        sector_results = []
        total_alloc = 0.0
        total_select = 0.0
        total_interact = 0.0
        total_port_ret = 0.0
        total_bench_ret = 0.0
        
        for sec in all_sectors:
            p = p_map.get(sec, {"weight": 0.0, "return": 0.0})
            b = b_map.get(sec, {"weight": 0.0, "return": 0.0})
            
            w_p, r_p = p["weight"], p["return"]
            w_b, r_b = b["weight"], b["return"]
            
            # Allocation Effect: (w_p - w_b) * r_b
            alloc = (w_p - w_b) * r_b
            # Selection Effect: w_b * (r_p - r_b)
            select = w_b * (r_p - r_b)
            # Interaction Effect: (w_p - w_b) * (r_p - r_b)
            interact = (w_p - w_b) * (r_p - r_b)
            
            total_alloc += alloc
            total_select += select
            total_interact += interact
            total_port_ret += w_p * r_p
            total_bench_ret += w_b * r_b
            
            sector_results.append({
                "sector": sec,
                "allocation_effect": round(alloc, 4),
                "selection_effect": round(select, 4),
                "interaction_effect": round(interact, 4),
                "total_excess": round(alloc + select + interact, 4)
            })
            
        excess_return = total_port_ret - total_bench_ret
        return {
            "portfolio_return": round(total_port_ret, 4),
            "benchmark_return": round(total_bench_ret, 4),
            "total_excess_return": round(excess_return, 4),
            "total_allocation_effect": round(total_alloc, 4),
            "total_selection_effect": round(total_select, 4),
            "total_interaction_effect": round(total_interact, 4),
            "sectors": sector_results
        }
