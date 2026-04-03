"""
Swarm Coordinator — Orchestrates All Agents
Manages the prediction market agent swarm with profit splitting
"""

import asyncio
from dataclasses import dataclass
from typing import List, Dict
from datetime import datetime

from agents import ScoutAgent, AnalystAgent, RiskAgent, TraderAgent

@dataclass
class SwarmConfig:
    scout_budget: float = 0.50  # Max spend on news
    risk_policy: dict = None
    profit_split: dict = None  # Agent profit shares

@dataclass
class SwarmRun:
    id: str
    started: datetime
    opportunities_found: int
    trades_executed: int
    total_spent: float
    total_wagered: float
    status: str

class SwarmCoordinator:
    """Orchestrates the prediction market agent swarm"""
    
    def __init__(self, config: SwarmConfig = None):
        self.config = config or SwarmConfig()
        
        # Default profit split
        self.profit_split = self.config.profit_split or {
            "scout": 0.20,    # 20% - found the opportunity
            "analyst": 0.15,  # 15% - validated it
            "trader": 0.25,   # 25% - executed the trade
            "risk": 0.10,     # 10% - kept us safe
            "treasury": 0.30  # 30% - reinvest
        }
        
        # Initialize agents
        self.scout = ScoutAgent(budget=self.config.scout_budget)
        self.analyst = AnalystAgent()
        self.risk = RiskAgent(policy=self.config.risk_policy)
        self.trader = TraderAgent()
        
        # Tracking
        self.runs: List[SwarmRun] = []
        self.total_profits = 0.0
        self.agent_earnings = {agent: 0.0 for agent in self.profit_split}
        
    async def run_swarm(self, topic: str = "all") -> SwarmRun:
        """Execute one full swarm cycle"""
        
        run_id = f"run_{len(self.runs)+1}"
        run = SwarmRun(
            id=run_id,
            started=datetime.now(),
            opportunities_found=0,
            trades_executed=0,
            total_spent=0,
            total_wagered=0,
            status="running"
        )
        
        print(f"\n🚀 Starting swarm run: {run_id}")
        print("=" * 50)
        
        # Step 1: Scout finds opportunities
        print("\n🔍 SCOUT: Searching for opportunities...")
        opportunities = await self.scout.scout(topic)
        run.opportunities_found = len(opportunities)
        run.total_spent = self.scout.spent
        print(f"   Found {len(opportunities)} opportunities (spent ${self.scout.spent:.2f})")
        
        if not opportunities:
            run.status = "completed_no_opportunities"
            self.runs.append(run)
            return run
        
        # Step 2: Analyst evaluates each opportunity
        print("\n🧠 ANALYST: Evaluating opportunities...")
        analyses = []
        for opp in opportunities:
            analysis = self.analyst.analyze(opp)
            analyses.append((opp, analysis))
            print(f"   {opp.market}: {analysis.recommendation} (edge: {analysis.edge:.1%}, EV: {analysis.expected_value:.2f})")
        
        # Step 3: Filter to actionable trades
        actionable = [(opp, analysis) for opp, analysis in analyses 
                      if analysis.recommendation in ("strong_buy", "buy")]
        print(f"   {len(actionable)} actionable trades")
        
        if not actionable:
            run.status = "completed_no_actionable"
            self.runs.append(run)
            return run
        
        # Step 4: Risk checks and trade execution
        print("\n🛡️ RISK + 💰 TRADER: Executing trades...")
        for opp, analysis in actionable:
            # Determine bet size based on confidence
            if analysis.recommendation == "strong_buy":
                bet_size = 10.00
            else:
                bet_size = 5.00
            
            # Risk check
            decision = self.risk.check_bet(
                market=analysis.market,
                direction=analysis.direction,
                amount=bet_size,
                edge=analysis.edge,
                ev=analysis.expected_value
            )
            
            if not decision.approved:
                print(f"   ❌ {analysis.market}: BLOCKED - {decision.reason}")
                continue
            
            # Adjust amount if needed
            final_amount = decision.adjusted_amount
            
            # Execute trade
            trade = await self.trader.execute_trade(
                market=analysis.market,
                direction=analysis.direction,
                amount=final_amount
            )
            
            if trade.status == "filled":
                # Record with risk agent
                self.risk.record_bet(
                    market=trade.market,
                    direction=trade.direction,
                    amount=trade.amount,
                    odds=trade.odds
                )
                run.trades_executed += 1
                run.total_wagered += trade.amount
                print(f"   ✅ {trade.market}: {trade.direction} ${trade.amount:.2f} @ {trade.odds:.2f}")
                print(f"      Potential payout: ${trade.potential_payout:.2f}")
            else:
                print(f"   ❌ {analysis.market}: Trade failed")
        
        run.status = "completed"
        self.runs.append(run)
        
        print("\n" + "=" * 50)
        print(f"✅ Run complete: {run.trades_executed} trades, ${run.total_wagered:.2f} wagered")
        
        return run
    
    def distribute_profits(self, amount: float) -> Dict[str, float]:
        """Distribute profits according to split"""
        distribution = {}
        for agent, share in self.profit_split.items():
            agent_share = amount * share
            distribution[agent] = agent_share
            self.agent_earnings[agent] += agent_share
        self.total_profits += amount
        return distribution
    
    def get_swarm_stats(self) -> dict:
        """Get comprehensive swarm statistics"""
        return {
            "total_runs": len(self.runs),
            "total_opportunities": sum(r.opportunities_found for r in self.runs),
            "total_trades": sum(r.trades_executed for r in self.runs),
            "total_spent_on_research": sum(r.total_spent for r in self.runs),
            "total_wagered": sum(r.total_wagered for r in self.runs),
            "total_profits": self.total_profits,
            "agent_earnings": self.agent_earnings,
            "agents": {
                "scout": self.scout.get_stats(),
                "analyst": self.analyst.get_stats(),
                "risk": self.risk.get_stats(),
                "trader": self.trader.get_stats(),
            }
        }
    
    def get_exposure_report(self) -> dict:
        """Get current risk exposure"""
        return self.risk.get_exposure_report()


if __name__ == "__main__":
    async def main():
        # Create swarm with custom config
        config = SwarmConfig(
            scout_budget=0.10,
            risk_policy={
                "max_single_bet": 10.00,
                "max_daily_loss": 50.00,
                "max_open_positions": 5,
                "max_per_market": 20.00,
                "velocity_limit": 20.00,
                "velocity_window": 60,
                "min_edge_required": 0.05,
                "min_ev_required": 0.05,
            }
        )
        
        coordinator = SwarmCoordinator(config)
        
        # Run the swarm
        run = await coordinator.run_swarm("politics")
        
        # Show stats
        print("\n📊 SWARM STATS")
        print("-" * 50)
        stats = coordinator.get_swarm_stats()
        print(f"Total runs: {stats['total_runs']}")
        print(f"Total opportunities: {stats['total_opportunities']}")
        print(f"Total trades: {stats['total_trades']}")
        print(f"Research spend: ${stats['total_spent_on_research']:.2f}")
        print(f"Total wagered: ${stats['total_wagered']:.2f}")
        
        print("\n📈 EXPOSURE REPORT")
        print("-" * 50)
        exposure = coordinator.get_exposure_report()
        print(f"Total exposure: ${exposure['total_exposure']:.2f}")
        print(f"Open positions: {exposure['position_count']}")
        for market, amount in exposure['by_market'].items():
            print(f"  {market}: ${amount:.2f}")
    
    asyncio.run(main())
