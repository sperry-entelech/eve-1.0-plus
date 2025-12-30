# Tier 2 Roadmap: Agentic Signal System

This is the future. AI agents that monitor prediction markets and generate signals automatically. We're not building this yet - we need to validate Tier 1 first.

## What MCP Is

MCP (Model Context Protocol) is an open standard for connecting AI assistants to external data sources. Think of it as USB for AI - a standardized way for Claude, GPT, etc. to read from and write to external systems.

Website: https://modelcontextprotocol.io

**Why it matters for Eve:**

Instead of scraping Polymarket or building custom integrations, we can use existing MCP servers that expose prediction market data in a standardized way. An AI agent can:
- Read current market prices
- Track price movements over time
- Get market metadata (resolution criteria, end dates)
- Eventually: place bets programmatically

## Existing MCP Servers for Polymarket

These are community-built. Quality varies.

### berlinbra/polymarket-mcp

Most active as of early 2025. Provides:
- Market search
- Current prices
- Order book depth
- Historical trades

This is our likely starting point.

### 0x79de/polymarket-mcp

Alternative implementation. Similar features, different design choices. Worth evaluating.

### bmorphism/polymarket-mcp

Experimental. Interesting approach but less maintained.

## What "Agentic Betting" Means Technically

```
┌───────────────────────────────────────────────────────┐
│                    Eve Agent                          │
│                                                       │
│  ┌─────────────┐   ┌─────────────┐   ┌────────────┐  │
│  │  Monitor    │   │  Analyze    │   │  Decide    │  │
│  │  Markets    │──▶│  Movement   │──▶│  Signal?   │  │
│  └─────────────┘   └─────────────┘   └────────────┘  │
│         │                                    │        │
│         ▼                                    ▼        │
│  ┌─────────────┐                     ┌────────────┐  │
│  │    MCP      │                     │   Human    │  │
│  │  Polymarket │                     │  Override  │  │
│  └─────────────┘                     └────────────┘  │
│                                              │        │
└──────────────────────────────────────────────┼────────┘
                                               ▼
                                       ┌────────────┐
                                       │  Tier 1    │
                                       │  Delivery  │
                                       └────────────┘
```

### Level 1: Monitoring

Agent watches markets for specific patterns:
- Price moved X% in Y minutes
- New market created matching criteria
- Market approaching resolution
- Unusual volume

No signals generated yet - just alerts to human expert.

### Level 2: Suggestions

Agent generates signal drafts based on rules:
- "ETH price > $5000" market at 30%, current ETH is $4950
- Agent drafts: "Yes on ETH > $5000, odds 3.33, confidence medium"
- Human reviews and approves before sending

### Level 3: Autonomous

Agent generates and publishes signals automatically:
- Defined criteria met → signal created → subscribers notified
- Human oversight via alerts and kill switches
- Full audit trail

### Level 4: Execution (maybe never)

Agent places bets on behalf of users. This is a regulatory minefield. Probably won't do this, but documenting for completeness.

## Prerequisites Before Building Tier 2

These need to be true:

1. **Tier 1 is working and profitable**
   - Proves demand for signals
   - Proves delivery infrastructure works
   - Provides revenue to fund development

2. **MCP infrastructure is stable**
   - Polymarket MCP servers are reliable
   - We've tested them extensively
   - We understand rate limits and failure modes

3. **We understand the betting edge**
   - What patterns actually predict +EV?
   - Backtested strategies against historical data
   - Realistic about what's automatable

4. **Legal/compliance clarity**
   - Where are our users located?
   - What regulations apply?
   - Is automated signal generation different from manual legally?

## Technical Implementation (Sketch)

```python
# Conceptual - not actual implementation

class PolymarketMonitor:
    """Watches Polymarket via MCP for signal opportunities."""

    def __init__(self, mcp_server: str, rules: list[Rule]):
        self.mcp = MCPClient(mcp_server)
        self.rules = rules

    async def scan(self) -> list[SignalCandidate]:
        """Check all active markets against rules."""
        markets = await self.mcp.get_active_markets()
        candidates = []

        for market in markets:
            for rule in self.rules:
                if rule.matches(market):
                    candidates.append(SignalCandidate(
                        market=market,
                        rule=rule,
                        confidence=rule.calculate_confidence(market)
                    ))

        return candidates

class Rule:
    """A condition that might generate a signal."""

    def matches(self, market: Market) -> bool:
        """Does this market match the rule?"""
        raise NotImplementedError

    def calculate_confidence(self, market: Market) -> str:
        """How confident are we in this signal?"""
        raise NotImplementedError

# Example rule
class PriceMomentumRule(Rule):
    """Signal when price moves X% in Y minutes."""

    def __init__(self, percent_move: float, time_window_minutes: int):
        self.percent_move = percent_move
        self.time_window = time_window_minutes

    def matches(self, market: Market) -> bool:
        old_price = market.price_at(minutes_ago=self.time_window)
        current_price = market.current_price
        move = abs(current_price - old_price) / old_price
        return move >= self.percent_move
```

## Risks

### Regulatory

- Sports betting is heavily regulated in most jurisdictions
- Prediction markets are in a gray area
- "Signal provider" vs "investment advisor" vs "gambling operator" - unclear which category we fall into
- Different rules in different countries

**Mitigation:** Get legal advice before launching. Consider geo-restrictions.

### Platform ToS

- Polymarket may not allow automated access
- Discord/Telegram may flag automated messages as spam
- Stripe may not allow gambling-adjacent businesses

**Mitigation:** Review ToS carefully. Have backup plans for each platform.

### Financial

- Signals might be wrong
- Users might lose money
- We might get blamed

**Mitigation:** Clear disclaimers. No financial advice claims. Track and publish signal accuracy.

### Technical

- MCP servers might be unreliable
- Market data might be delayed
- Agent might generate bad signals during outages

**Mitigation:** Extensive monitoring. Human override always available. Gradual rollout.

## Open Questions

Things we haven't figured out:

1. **How do we backtest strategies?**
   - Need historical Polymarket data
   - Need to account for execution slippage
   - Need realistic bet sizing

2. **What's our edge?**
   - Are we smarter than the market?
   - Or just faster?
   - Or providing convenience, not alpha?

3. **How do we measure signal quality?**
   - Win rate alone isn't enough
   - Need ROI at given stake sizes
   - Need to track closing line value

4. **Who approves signals?**
   - Full automation is risky
   - Human review doesn't scale
   - Hybrid approach details unclear

5. **How do we handle Polymarket API changes?**
   - MCP servers need maintenance
   - Who's responsible?
   - Fork and maintain ourselves?

6. **Multi-market complexity**
   - Start with Polymarket only
   - Later: sports books, other prediction markets
   - Each needs different integration

## Timeline (Very Rough)

This is speculative. Depends entirely on Tier 1 success.

| Phase | Focus | Duration |
|-------|-------|----------|
| T2.0 | MCP integration research | 2-4 weeks |
| T2.1 | Monitoring agent (no signals) | 4-6 weeks |
| T2.2 | Signal suggestions (human approved) | 4-8 weeks |
| T2.3 | Semi-autonomous signals | 8-12 weeks |
| T2.4 | Full autonomous (if ever) | TBD |

Total: 4-6 months after Tier 1 is stable, if we decide to proceed.

## Resources

- MCP Specification: https://modelcontextprotocol.io
- Polymarket API Docs: https://docs.polymarket.com
- berlinbra/polymarket-mcp: https://github.com/berlinbra/polymarket-mcp
- Anthropic MCP blog post: search for "Anthropic Model Context Protocol announcement"
