"""
Analyst Agent — Sentiment & Probability Analysis
Scores opportunities and calculates expected value
"""

from dataclasses import dataclass
from typing import Optional
import random

@dataclass
class Analysis:
    market: str
    direction: str
    scout_confidence: float
    sentiment_score: float  # -1 to 1
    market_odds: float  # current market probability
    edge: float  # our confidence - market odds
    expected_value: float
    recommendation: str  # "strong_buy", "buy", "hold", "avoid"
    reasoning: str

class AnalystAgent:
    """Analyzes opportunities and calculates expected value"""
    
    def __init__(self):
        self.analyses_completed = 0
        
        # Simulated current market odds (would come from Polymarket API)
        self.market_odds = {
            "fed-rate-cut-june": 0.62,
            "trump-wins-2024": 0.58,
            "btc-100k-2026": 0.55,
            "gpt5-before-june": 0.75,
            "lakers-win-championship": 0.35,
        }
    
    def get_market_odds(self, market: str) -> float:
        """Get current market odds (simulated)"""
        return self.market_odds.get(market, 0.50)
    
    def calculate_sentiment(self, headline: str) -> float:
        """Calculate sentiment score from headline"""
        # Simple keyword-based sentiment (demo)
        positive_words = ["wins", "leads", "record", "announces", "signals", "advance"]
        negative_words = ["loses", "falls", "drops", "fails", "delays", "crashes"]
        
        headline_lower = headline.lower()
        score = 0.0
        
        for word in positive_words:
            if word in headline_lower:
                score += 0.2
        for word in negative_words:
            if word in headline_lower:
                score -= 0.2
                
        return max(-1.0, min(1.0, score))
    
    def analyze(self, opportunity) -> Analysis:
        """Analyze an opportunity from Scout"""
        
        market_odds = self.get_market_odds(opportunity.market)
        sentiment = self.calculate_sentiment(opportunity.headline)
        
        # Adjust confidence based on sentiment
        adjusted_confidence = opportunity.confidence
        if opportunity.direction == "YES":
            adjusted_confidence += sentiment * 0.1
        else:
            adjusted_confidence -= sentiment * 0.1
        adjusted_confidence = max(0.1, min(0.95, adjusted_confidence))
        
        # Calculate edge (our confidence vs market)
        if opportunity.direction == "YES":
            edge = adjusted_confidence - market_odds
        else:
            edge = (1 - adjusted_confidence) - (1 - market_odds)
        
        # Expected value calculation
        # EV = (probability of winning * payout) - (probability of losing * stake)
        # For binary markets: EV = (our_prob * (1/market_odds - 1)) - ((1 - our_prob) * 1)
        if opportunity.direction == "YES":
            win_prob = adjusted_confidence
            payout_ratio = (1 / market_odds) - 1 if market_odds > 0 else 0
        else:
            win_prob = 1 - adjusted_confidence
            payout_ratio = (1 / (1 - market_odds)) - 1 if market_odds < 1 else 0
            
        ev = (win_prob * payout_ratio) - ((1 - win_prob) * 1)
        
        # Recommendation based on edge and EV
        if edge > 0.15 and ev > 0.2:
            recommendation = "strong_buy"
            reasoning = f"Strong edge ({edge:.1%}) with positive EV ({ev:.2f})"
        elif edge > 0.08 and ev > 0.1:
            recommendation = "buy"
            reasoning = f"Moderate edge ({edge:.1%}) with acceptable EV ({ev:.2f})"
        elif edge > 0 and ev > 0:
            recommendation = "hold"
            reasoning = f"Small edge ({edge:.1%}), marginal EV ({ev:.2f})"
        else:
            recommendation = "avoid"
            reasoning = f"No edge ({edge:.1%}) or negative EV ({ev:.2f})"
        
        self.analyses_completed += 1
        
        return Analysis(
            market=opportunity.market,
            direction=opportunity.direction,
            scout_confidence=opportunity.confidence,
            sentiment_score=sentiment,
            market_odds=market_odds,
            edge=edge,
            expected_value=ev,
            recommendation=recommendation,
            reasoning=reasoning
        )
    
    def get_stats(self) -> dict:
        return {
            "agent": "analyst",
            "analyses_completed": self.analyses_completed
        }


if __name__ == "__main__":
    from scout import ScoutAgent, Opportunity
    
    # Test with mock opportunity
    opp = Opportunity(
        news_id="test",
        headline="Fed signals potential rate cut in June",
        market="fed-rate-cut-june",
        direction="YES",
        confidence=0.72,
        source_cost=0.01
    )
    
    analyst = AnalystAgent()
    analysis = analyst.analyze(opp)
    print(f"Market: {analysis.market}")
    print(f"Direction: {analysis.direction}")
    print(f"Edge: {analysis.edge:.1%}")
    print(f"EV: {analysis.expected_value:.2f}")
    print(f"Recommendation: {analysis.recommendation}")
    print(f"Reasoning: {analysis.reasoning}")
