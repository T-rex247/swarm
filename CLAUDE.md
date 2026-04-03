# Prediction Market Swarm

**Track:** 04 — Multi-Agent Systems  
**Tagline:** Four agents. One wallet. They trade while you sleep.

## What This Is
Four specialized agents working together to trade prediction markets:
- **Scout** — Crawls news via Firecrawl x402
- **Analyst** — Sentiment analysis + EV calculation
- **Risk** — Policy enforcement + exposure limits
- **Trader** — Executes trades on Polymarket/Kalshi

## Stack
- Python 3.11+
- FastAPI
- Async coordination

## Run
```bash
python3 -m uvicorn server:app --host 0.0.0.0 --port 8504
```

## Key Files
- `coordinator.py` — Swarm orchestration + profit splitting
- `agents/scout.py` — News discovery
- `agents/analyst.py` — Sentiment analysis
- `agents/risk.py` — OWS policy engine
- `agents/trader.py` — Trade execution
- `static/index.html` — Dashboard UI

## Architecture
```
Coordinator
    ├── Scout (x402) → finds opportunities
    ├── Analyst → evaluates edge + EV
    ├── Risk → checks policy → approve/deny
    └── Trader (x402) → executes trades
```

## Profit Split
- Scout: 20%
- Analyst: 15%
- Trader: 25%
- Risk: 10%
- Treasury: 30%

## Wallet
- Chain: Base
- Token: USDC
- Address: 0xDf63BAee21259c7B69ddEf922B6e5254105991a3
