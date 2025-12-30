# Eve 1

A signal delivery system for sports betting and prediction market picks.

## What This Is

Eve 1 takes betting signals from human experts and delivers them to paying subscribers via Discord and Telegram. That's it. No AI magic in v1 - just a reliable pipe from expert → subscriber.

**Current status:** Specced out, not built yet. See [docs/HONEST-STATUS.md](docs/HONEST-STATUS.md).

## Who It's For

- **Subscribers:** People who want +EV betting picks delivered to their Discord/Telegram
- **Experts:** People with an edge who want to monetize their picks
- **Operators:** You, running the community and managing subscriptions

## How It Works

```
Expert inputs pick → Eve formats it → Queues for delivery → Bot posts to Discord/Telegram → Delivery confirmed
```

Signals look like this when delivered:

```
🎯 NFL | Week 15
Pick: Chiefs -3.5
Odds: -110 (1.91)
Confidence: High
Stake: 2 units

Reasoning: Line moved from -2.5, sharps hammered Chiefs...
```

## Project Structure

```
eve-1/
├── docs/           # Architecture, specs, roadmap
├── src/
│   ├── bot/        # Discord/Telegram delivery
│   ├── admin/      # Signal input interface
│   ├── core/       # Signal processing
│   └── integrations/  # Stripe, future MCP connectors
├── config/         # Environment and config schemas
└── scripts/        # Setup and deployment
```

## Quick Start

```bash
# Clone and setup
git clone https://github.com/sperry-entelech/eve-1.0-plus.git
cd eve-1.0-plus
./scripts/setup.sh

# Configure
cp config/example.env .env
# Edit .env with your Discord/Telegram tokens

# Run (once built)
python -m src.bot.main
```

## Tech Stack

- **Python 3.11+** - because it's what we know
- **SQLite** (MVP) → **Postgres** (scale) - simple first
- **Discord.py + python-telegram-bot** - proven libraries
- **Stripe** - subscriptions and payments

## Roadmap

**Tier 1 (MVP):** Manual signal input → Bot delivery → Basic analytics

**Tier 2 (Future):** AI agents that monitor Polymarket via MCP, generate signals automatically. See [TIER2-ROADMAP.md](docs/TIER2-ROADMAP.md).

## Docs

- [ARCHITECTURE.md](docs/ARCHITECTURE.md) - System design and technical decisions
- [TIER1-SPEC.md](docs/TIER1-SPEC.md) - Detailed MVP specification
- [TIER2-ROADMAP.md](docs/TIER2-ROADMAP.md) - Future agentic system
- [DEPLOYMENT.md](docs/DEPLOYMENT.md) - How to deploy
- [HONEST-STATUS.md](docs/HONEST-STATUS.md) - What's actually done

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). We're especially looking for help with Discord bot experience and payment integration.

## License

MIT - See [LICENSE](LICENSE)
