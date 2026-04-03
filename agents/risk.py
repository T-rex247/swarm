"""
Risk Agent — Position & Exposure Management
Enforces spending limits via OWS policy engine
"""

from dataclasses import dataclass
from typing import Dict, List, Optional
from datetime import datetime, timedelta

@dataclass
class Position:
    market: str
    direction: str
    amount: float
    entry_odds: float
    timestamp: datetime

@dataclass
class RiskDecision:
    approved: bool
    reason: str
    max_allowed: float
    adjusted_amount: float

class RiskAgent:
    """Manages risk and enforces OWS spending policies"""
    
    def __init__(self, policy: dict = None):
        # Default OWS-style policy
        self.policy = policy or {
            "max_single_bet": 10.00,
            "max_daily_loss": 50.00,
            "max_open_positions": 5,
            "max_per_market": 20.00,
            "velocity_limit": 20.00,  # per hour
            "velocity_window": 60,  # minutes
            "min_edge_required": 0.05,  # 5% edge minimum
            "min_ev_required": 0.05,
        }
        
        self.positions: List[Position] = []
        self.daily_pnl = 0.0
        self.recent_bets: List[tuple] = []  # (timestamp, amount)
        self.decisions_made = 0
        
    def get_velocity(self) -> float:
        """Calculate recent betting velocity ($/hour)"""
        cutoff = datetime.now() - timedelta(minutes=self.policy["velocity_window"])
        recent = [amt for ts, amt in self.recent_bets if ts > cutoff]
        return sum(recent)
    
    def get_market_exposure(self, market: str) -> float:
        """Get total exposure to a specific market"""
        return sum(p.amount for p in self.positions if p.market == market)
    
    def check_bet(self, market: str, direction: str, amount: float, 
                  edge: float, ev: float) -> RiskDecision:
        """Check if a bet is allowed under current policy"""
        
        self.decisions_made += 1
        
        # Check 1: Single bet limit
        if amount > self.policy["max_single_bet"]:
            return RiskDecision(
                approved=False,
                reason=f"Exceeds max single bet (${self.policy['max_single_bet']})",
                max_allowed=self.policy["max_single_bet"],
                adjusted_amount=self.policy["max_single_bet"]
            )
        
        # Check 2: Daily loss limit
        if self.daily_pnl < -self.policy["max_daily_loss"]:
            return RiskDecision(
                approved=False,
                reason=f"Daily loss limit hit (${self.policy['max_daily_loss']})",
                max_allowed=0,
                adjusted_amount=0
            )
        
        # Check 3: Open positions limit
        if len(self.positions) >= self.policy["max_open_positions"]:
            # Check if this is adding to existing position
            existing = [p for p in self.positions if p.market == market]
            if not existing:
                return RiskDecision(
                    approved=False,
                    reason=f"Max open positions ({self.policy['max_open_positions']})",
                    max_allowed=0,
                    adjusted_amount=0
                )
        
        # Check 4: Per-market exposure
        market_exposure = self.get_market_exposure(market)
        remaining_market = self.policy["max_per_market"] - market_exposure
        if amount > remaining_market:
            if remaining_market <= 0:
                return RiskDecision(
                    approved=False,
                    reason=f"Max exposure to {market} reached",
                    max_allowed=0,
                    adjusted_amount=0
                )
            return RiskDecision(
                approved=True,
                reason=f"Reduced to stay under market limit",
                max_allowed=remaining_market,
                adjusted_amount=remaining_market
            )
        
        # Check 5: Velocity limit
        current_velocity = self.get_velocity()
        if current_velocity + amount > self.policy["velocity_limit"]:
            remaining_velocity = self.policy["velocity_limit"] - current_velocity
            if remaining_velocity <= 0:
                return RiskDecision(
                    approved=False,
                    reason=f"Velocity limit hit (${self.policy['velocity_limit']}/hr)",
                    max_allowed=0,
                    adjusted_amount=0
                )
            return RiskDecision(
                approved=True,
                reason=f"Reduced due to velocity limit",
                max_allowed=remaining_velocity,
                adjusted_amount=min(amount, remaining_velocity)
            )
        
        # Check 6: Minimum edge
        if edge < self.policy["min_edge_required"]:
            return RiskDecision(
                approved=False,
                reason=f"Edge too low ({edge:.1%} < {self.policy['min_edge_required']:.0%})",
                max_allowed=0,
                adjusted_amount=0
            )
        
        # Check 7: Minimum EV
        if ev < self.policy["min_ev_required"]:
            return RiskDecision(
                approved=False,
                reason=f"EV too low ({ev:.2f} < {self.policy['min_ev_required']})",
                max_allowed=0,
                adjusted_amount=0
            )
        
        # All checks passed
        return RiskDecision(
            approved=True,
            reason="All risk checks passed",
            max_allowed=amount,
            adjusted_amount=amount
        )
    
    def record_bet(self, market: str, direction: str, amount: float, odds: float):
        """Record a bet after it's placed"""
        self.positions.append(Position(
            market=market,
            direction=direction,
            amount=amount,
            entry_odds=odds,
            timestamp=datetime.now()
        ))
        self.recent_bets.append((datetime.now(), amount))
    
    def record_settlement(self, market: str, won: bool, pnl: float):
        """Record settlement of a position"""
        self.positions = [p for p in self.positions if p.market != market]
        self.daily_pnl += pnl
    
    def get_stats(self) -> dict:
        return {
            "agent": "risk",
            "open_positions": len(self.positions),
            "daily_pnl": self.daily_pnl,
            "velocity": self.get_velocity(),
            "decisions_made": self.decisions_made
        }
    
    def get_exposure_report(self) -> dict:
        """Get full exposure report"""
        by_market = {}
        for p in self.positions:
            if p.market not in by_market:
                by_market[p.market] = 0
            by_market[p.market] += p.amount
            
        return {
            "total_exposure": sum(p.amount for p in self.positions),
            "by_market": by_market,
            "position_count": len(self.positions),
            "daily_pnl": self.daily_pnl,
            "velocity_1h": self.get_velocity()
        }


if __name__ == "__main__":
    risk = RiskAgent()
    
    # Test various scenarios
    tests = [
        ("fed-rate-cut-june", "YES", 5.00, 0.10, 0.15),  # Should pass
        ("fed-rate-cut-june", "YES", 15.00, 0.10, 0.15),  # Over single bet limit
        ("btc-100k", "YES", 5.00, 0.02, 0.15),  # Edge too low
        ("btc-100k", "YES", 5.00, 0.10, 0.02),  # EV too low
    ]
    
    for market, direction, amount, edge, ev in tests:
        decision = risk.check_bet(market, direction, amount, edge, ev)
        print(f"{market} ${amount}: {'✅' if decision.approved else '❌'} {decision.reason}")
