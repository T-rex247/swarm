"""
Prediction Market Swarm API
Multi-agent coordination with OWS policy controls

Run: uvicorn server:app --host 0.0.0.0 --port 8504
"""

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional
from pathlib import Path
import asyncio

from coordinator import SwarmCoordinator, SwarmConfig

app = FastAPI(
    title="Prediction Market Swarm",
    description="Multi-agent prediction market trading with OWS policy controls",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve static files
static_dir = Path(__file__).parent / "static"
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=static_dir), name="static")

# Global swarm instance
swarm: Optional[SwarmCoordinator] = None


class PolicyUpdate(BaseModel):
    max_single_bet: float = 10.00
    max_daily_loss: float = 50.00
    max_open_positions: int = 5
    max_per_market: float = 20.00
    velocity_limit: float = 20.00
    min_edge_required: float = 0.05
    min_ev_required: float = 0.05


class RunRequest(BaseModel):
    topic: str = "all"


# ============================================================
# ENDPOINTS
# ============================================================

@app.get("/")
async def root():
    """Serve UI"""
    index_file = Path(__file__).parent / "static" / "index.html"
    if index_file.exists():
        return FileResponse(index_file)
    return await api_info()


@app.get("/api")
async def api_info():
    """API info"""
    return {
        "name": "Prediction Market Swarm",
        "tagline": "Multi-agent trading with OWS policy controls",
        "version": "1.0.0",
        "agents": ["scout", "analyst", "risk", "trader"],
        "endpoints": {
            "GET /stats": "Swarm statistics",
            "GET /exposure": "Current risk exposure",
            "GET /agents": "Individual agent stats",
            "POST /run": "Execute swarm cycle",
            "POST /policy": "Update risk policy",
        }
    }


@app.get("/stats")
async def get_stats():
    """Get swarm statistics"""
    global swarm
    if not swarm:
        swarm = SwarmCoordinator()
    return swarm.get_swarm_stats()


@app.get("/exposure")
async def get_exposure():
    """Get current risk exposure"""
    global swarm
    if not swarm:
        swarm = SwarmCoordinator()
    return swarm.get_exposure_report()


@app.get("/agents")
async def get_agents():
    """Get individual agent stats"""
    global swarm
    if not swarm:
        swarm = SwarmCoordinator()
    return {
        "scout": swarm.scout.get_stats(),
        "analyst": swarm.analyst.get_stats(),
        "risk": swarm.risk.get_stats(),
        "trader": swarm.trader.get_stats(),
    }


@app.get("/policy")
async def get_policy():
    """Get current risk policy"""
    global swarm
    if not swarm:
        swarm = SwarmCoordinator()
    return swarm.risk.policy


@app.post("/policy")
async def update_policy(policy: PolicyUpdate):
    """Update risk policy"""
    global swarm
    if not swarm:
        swarm = SwarmCoordinator()
    
    swarm.risk.policy = {
        "max_single_bet": policy.max_single_bet,
        "max_daily_loss": policy.max_daily_loss,
        "max_open_positions": policy.max_open_positions,
        "max_per_market": policy.max_per_market,
        "velocity_limit": policy.velocity_limit,
        "velocity_window": 60,
        "min_edge_required": policy.min_edge_required,
        "min_ev_required": policy.min_ev_required,
    }
    
    return {"success": True, "policy": swarm.risk.policy}


@app.post("/run")
async def run_swarm(request: RunRequest):
    """Execute one swarm cycle"""
    global swarm
    if not swarm:
        swarm = SwarmCoordinator()
    
    run = await swarm.run_swarm(request.topic)
    
    return {
        "run_id": run.id,
        "status": run.status,
        "opportunities_found": run.opportunities_found,
        "trades_executed": run.trades_executed,
        "total_spent": run.total_spent,
        "total_wagered": run.total_wagered,
    }


@app.post("/reset")
async def reset_swarm():
    """Reset swarm state"""
    global swarm
    swarm = SwarmCoordinator()
    return {"success": True, "message": "Swarm reset"}


# ============================================================
# STARTUP
# ============================================================

@app.on_event("startup")
async def startup():
    """Initialize swarm on startup"""
    global swarm
    swarm = SwarmCoordinator()
    print("✅ Prediction Market Swarm ready")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8504)
