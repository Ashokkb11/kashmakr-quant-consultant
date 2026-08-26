from fastapi import FastAPI, Body
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
from typing import Dict, Any, List

try:
    from backend.tough_01_options_pricing import OptionsPricingEngine
    from backend.tough_02_monte_carlo_var import MonteCarloVaREngine
    from backend.tough_04_stat_arb_pairs import PairsTradingBacktester
    from backend.tough_05_sse_streaming_parser import SSEEventStreamParser
    from backend.tough_09_bhb_attribution import BHBAttributionEngine
    from backend.tough_10_fund_fee_hwm import FundFeeDragEngine
except ImportError:
    from tough_01_options_pricing import OptionsPricingEngine
    from tough_02_monte_carlo_var import MonteCarloVaREngine
    from tough_04_stat_arb_pairs import PairsTradingBacktester
    from tough_05_sse_streaming_parser import SSEEventStreamParser
    from tough_09_bhb_attribution import BHBAttributionEngine
    from tough_10_fund_fee_hwm import FundFeeDragEngine

app = FastAPI(title="KashMakr AI Quantitative Consultant Fleet")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

frontend_dir = Path(__file__).parent.parent / "frontend"

@app.get("/health")
@app.head("/health")
def health():
    return {"status": "ok", "service": "kashmakr-quant-consultant", "engines_active": 6}

@app.get("/", response_class=HTMLResponse)
@app.head("/")
def home():
    index_file = frontend_dir / "index.html"
    if index_file.exists():
        return HTMLResponse(content=index_file.read_text(encoding="utf-8"))
    return HTMLResponse(content="<h1>KashMakr Quant Consultant Live Service</h1>")

@app.post("/api/options-pricing")
def options_pricing(payload: Dict[str, Any] = Body(...)):
    engine = OptionsPricingEngine()
    S = float(payload.get("S", 100.0))
    K = float(payload.get("K", 100.0))
    T = float(payload.get("T", 1.0))
    r = float(payload.get("r", 0.05))
    sigma = float(payload.get("sigma", 0.2))
    opt_type = payload.get("option_type", "call")
    return engine.calculate_greeks(S, K, T, r, sigma, opt_type)

@app.post("/api/monte-carlo-var")
def monte_carlo_var(payload: Dict[str, Any] = Body(...)):
    engine = MonteCarloVaREngine()
    val = float(payload.get("portfolio_value", 1_000_000.0))
    w = payload.get("weights", [0.5, 0.5])
    mu = payload.get("mu", [0.08, 0.08])
    cov = payload.get("cov", [[0.04, 0.038], [0.038, 0.04]])
    conf = float(payload.get("confidence", 0.95))
    horizon = int(payload.get("horizon_days", 10))
    return engine.compute_var_cvar(val, w, mu, cov, conf, horizon)

@app.post("/api/stat-arb-pairs")
def stat_arb_pairs(payload: Dict[str, Any] = Body(...)):
    engine = PairsTradingBacktester()
    price_a = payload.get("price_a") or [100 + 5 * (i % 4 - 1.5) for i in range(60)]
    price_b = payload.get("price_b") or [100 for _ in range(60)]
    hedge = float(payload.get("hedge_ratio", 1.0))
    entry = float(payload.get("entry_z", 1.0))
    exit_z = float(payload.get("exit_z", 0.2))
    return engine.run_backtest(price_a, price_b, hedge, entry, exit_z)

@app.post("/api/bhb-attribution")
def bhb_attribution(payload: Dict[str, Any] = Body(...)):
    engine = BHBAttributionEngine()
    port = payload.get("portfolio_sectors") or [
        {"sector": "Technology", "weight": 0.6, "return": 0.15},
        {"sector": "Healthcare", "weight": 0.4, "return": 0.05}
    ]
    bench = payload.get("benchmark_sectors") or [
        {"sector": "Technology", "weight": 0.4, "return": 0.10},
        {"sector": "Healthcare", "weight": 0.6, "return": 0.04}
    ]
    return engine.calculate_attribution(port, bench)

@app.post("/api/fund-fee-drag")
def fund_fee_drag(payload: Dict[str, Any] = Body(...)):
    engine = FundFeeDragEngine()
    aum = float(payload.get("initial_aum", 10_000_000.0))
    rets = payload.get("returns") or [0.20, -0.15, 0.10, 0.25]
    mgmt = float(payload.get("mgmt_fee_rate", 0.02))
    perf = float(payload.get("perf_fee_rate", 0.20))
    hurdle = float(payload.get("hurdle_rate", 0.05))
    return engine.calculate_fees(aum, rets, mgmt, perf, hurdle)
