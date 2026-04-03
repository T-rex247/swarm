"""
Trader Agent — Executes Trades
Places bets on Polymarket/Kalshi via x402
"""

from dataclasses import dataclass
from typing import Optional
from datetime import datetime
import random

@dataclass 
class Trade:
    id: str
    market: str
    direction: str
    amount: float
    odds: float
    potential_payout: float
    timestamp: datetime
    status: str  # "pending", "filled", "failed"
    tx_hash: Optional[str] = None

class TraderAgent:
    """Executes trades on prediction markets"""
    
    def __init__(self, wallet_address: str = "0xDf63BAee21259c7B69ddEf922B6e5254105991a3"):
        self.wallet = wallet_address
        self.trades: list[Trade] = []
        self.total_wagered = 0.0
        self.total_won = 0.0
        self.total_lost = 0.0
        
        # Simulated market prices
        self.markets = {
            "fed-rate-cut-june": {"yes": 0.62, "no": 0.38},
            "trump-wins-2024": {"yes": 0.58, "no": 0.42},
            "btc-100k-2026": {"yes": 0.55, "no": 0.45},
            "gpt5-before-june": {"yes": 0.75, "no": 0.25},
            "lakers-win-championship": {"yes": 0.35, "no": 0.65},
        }
    
    def get_market_price(self, market: str, direction: str) -> Optional[float]:
        """Get current market price"""
        if market in self.markets:
            return self.markets[market].get(direction.lower())
        return None
    
    async def execute_trade(self, market: str, direction: str, amount: float) -> Trade:
        """Execute a trade (simulated x402 payment)"""
        
        odds = self.get_market_price(market, direction)
        if not odds:
            return Trade(
                id=f"t{len(self.trades)+1}",
                market=market,
                direction=direction,
                amount=amount,
                odds=0,
                potential_payout=0,
                timestamp=datetime.now(),
                status="failed"
            )
        
        # Calculate potential payout
        # If you bet $10 at 0.60 odds, you get $10/0.60 = $16.67 if you win
        potential_payout = amount / odds if odds > 0 else 0
        
        # Simulate x402 payment flow
        # In production: actual blockchain transaction
        tx_hash = f"0x{random.randint(0, 2**64):016x}"
        
        trade = Trade(
            id=f"t{len(self.trades)+1}",
            market=market,
            direction=direction,
            amount=amount,
            odds=odds,
            potential_payout=potential_payout,
            timestamp=datetime.now(),
            status="filled",
            tx_hash=tx_hash
        )
        
        self.trades.append(trade)
        self.total_wagered += amount
        
        return trade
    
    def simulate_settlement(self, trade_id: str, won: bool) -> float:
        """Simulate trade settlement"""
        trade = next((t for t in self.trades if t.id == trade_id), None)
        if not trade:
            return 0.0
            
        if won:
            profit = trade.potential_payout - trade.amount
            self.total_won += trade.potential_payout
            return profit
        else:
            self.total_lost += trade.amount
            return -trade.amount
    
    def get_open_trades(self) -> list[Trade]:
        """Get all open trades"""
        return [t for t in self.trades if t.status == "filled"]
    
    def get_stats(self) -> dict:
        return {
            "agent": "trader",
            "wallet": self.wallet,
            "total_trades": len(self.trades),
            "total_wagered": self.total_wagered,
            "total_won": self.total_won,
            "total_lost": self.total_lost,
            "net_pnl": self.total_won - self.total_lost - self.total_wagered
        }


if __name__ == "__main__":
    import asyncio
    
    async def test():
        trader = TraderAgent()
        
        # Execute some trades
        trade1 = await trader.execute_trade("fed-rate-cut-june", "YES", 5.00)
        print(f"Trade 1: {trade1.market} {trade1.direction} ${trade1.amount} @ {trade1.odds}")
        print(f"  Potential payout: ${trade1.potential_payout:.2f}")
        print(f"  TX: {trade1.tx_hash}")
        
        trade2 = await trader.execute_trade("btc-100k-2026", "YES", 10.00)
        print(f"Trade 2: {trade2.market} {trade2.direction} ${trade2.amount} @ {trade2.odds}")
        
        # Simulate settlement
        pnl = trader.simulate_settlement(trade1.id, won=True)
        print(f"Trade 1 settled: {'WON' if pnl > 0 else 'LOST'} ${abs(pnl):.2f}")
        
        print(trader.get_stats())
    
    asyncio.run(test())
