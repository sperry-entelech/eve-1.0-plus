# Architecture

How Eve 1 is structured and why we made these choices.

## System Overview

```
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│   Admin     │────▶│    Core      │────▶│    Bot      │
│  Interface  │     │  (Signals)   │     │  (Delivery) │
└─────────────┘     └──────────────┘     └─────────────┘
                           │
                    ┌──────┴──────┐
                    │   Database  │
                    │   (SQLite)  │
                    └─────────────┘
```

## Components

### Admin Interface (`src/admin/`)

A simple web form where experts input picks. Not a full CMS - just:
- Signal input form (market, pick, odds, confidence, reasoning)
- View pending/sent signals
- Basic subscriber management

For MVP, this is a single-user interface. Authentication is just a password check. We'll add proper auth when we have multiple experts.

### Core (`src/core/`)

The brains. Handles:
- Signal validation (is this a real market? are odds formatted correctly?)
- Signal formatting (different formats for Discord vs Telegram)
- Queue management (what to send, in what order)
- Delivery tracking (did it actually get delivered?)

### Bot (`src/bot/`)

The delivery mechanism. Runs as a daemon, watches the queue, posts signals.

Two bots, same codebase:
- Discord bot posts to configured channels
- Telegram bot posts to configured groups/channels

Both support:
- Posting signals
- Responding to basic commands (`/status`, `/subscribe`)
- Tracking delivery confirmations

### Integrations (`src/integrations/`)

External services:
- **Stripe:** Subscription management, payment processing
- **MCP (future):** Polymarket data feeds for Tier 2

## Technical Decisions

### Why Discord/Telegram First?

Bettors are already there. They're in Discord servers and Telegram groups talking about picks. Meeting them where they are means:
- Zero onboarding friction
- No app to download
- Notifications already set up

We considered building a custom app. Decided against it because:
- 3-6 month delay for MVP
- Have to convince users to install another app
- Push notification reliability is a nightmare

### Why Manual Signal Input for MVP?

We need to validate that people will pay for signals before we automate signal generation. Manual input means:
- We can launch in weeks, not months
- We can iterate on signal format based on feedback
- Experts can add context that's hard to automate

Automation is Tier 2. If nobody pays, we save the engineering effort.

### Database: SQLite → Postgres

**MVP (SQLite):**
- Zero ops burden
- Single file, easy backups
- Good enough for thousands of signals and subscribers

**Scale (Postgres):**
- When we hit concurrent write bottlenecks
- When we need better query performance for analytics
- When we have multiple bot instances

The migration path is straightforward since we're using an ORM (SQLAlchemy). Schema stays the same.

### Why Stripe for Payments?

Considered:
- **Stripe:** Well-documented, handles subscriptions natively, we've used it before
- **Paddle:** Handles sales tax automatically, but higher fees
- **Crypto payments:** Users asked for it, but adds complexity for MVP

Going with Stripe because:
- Subscription lifecycle (trial, active, churned) is handled
- Good Discord integration exists (some communities use Stripe + Discord roles)
- We can add crypto later as a secondary option

### Signal Format

A signal has these fields:

```python
{
    "id": "sig_abc123",
    "market": "NFL",                    # or "Polymarket:presidential-election"
    "pick": "Chiefs -3.5",              # the actual bet
    "odds": 1.91,                       # decimal odds at signal time
    "confidence": "high",               # high/medium/low
    "stake_suggestion": 2.0,            # units (optional)
    "reasoning": "Line moved from...",  # why this pick (optional)
    "created_at": "2024-01-15T10:30:00Z",
    "expires_at": "2024-01-15T18:00:00Z"  # when pick is no longer valid
}
```

**Why decimal odds?**
- American odds confuse international users
- Decimal odds are unambiguous (1.91 means you get $1.91 back per $1)
- Easy to convert to other formats on display

**Why expiration?**
- Betting signals are time-sensitive
- Users shouldn't act on stale picks
- Bot can show "EXPIRED" if someone sees it late

### MCP Integration Path (Tier 2)

MCP (Model Context Protocol) lets AI agents interact with external data sources. For Eve 2:

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Claude    │────▶│  MCP Server │────▶│  Polymarket │
│   Agent     │◀────│  (polymarket)│◀────│    API      │
└─────────────┘     └─────────────┘     └─────────────┘
```

Existing MCP servers for Polymarket:
- `berlinbra/polymarket-mcp` - most active
- `0x79de/polymarket-mcp` - alternative implementation
- `bmorphism/polymarket-mcp` - experimental

We'll use `berlinbra/polymarket-mcp` as the starting point for integration.

## Data Flow

### Signal Creation → Delivery

```
1. Expert opens admin interface
2. Fills in signal form, submits
3. Core validates signal (format, required fields)
4. Signal saved to DB with status="pending"
5. Queue processor picks up signal
6. Bot formats signal for each platform
7. Bot posts to Discord/Telegram
8. Delivery confirmed, status="delivered"
9. If failure, retry with backoff, eventually status="failed"
```

### Subscription Flow

```
1. User clicks subscribe link
2. Redirected to Stripe checkout
3. Payment succeeds
4. Stripe webhook fires
5. We create/update subscriber record
6. Bot grants access (Discord role, Telegram invite)
7. User starts receiving signals
```

## Error Handling

### Discord Down

- Signals queue up in DB
- Bot retries with exponential backoff (1s, 2s, 4s, 8s, max 5 min)
- After 1 hour of failures, alert admin
- Signals eventually marked "failed" after 24 hours

### Telegram Down

Same as Discord. Both platforms are independent - one being down doesn't affect the other.

### Payment Webhook Fails

- Stripe retries automatically
- We log all webhook events
- Worst case: user pays but access is delayed
- Admin dashboard shows "pending" subscriptions for manual review

## Security Considerations

- Admin interface behind authentication (password for MVP, OAuth later)
- Database file not in web-accessible directory
- Bot tokens in environment variables, not code
- Stripe webhook signature verification
- Rate limiting on all endpoints

## What's Not Covered Yet

Things we haven't fully figured out:
- Multi-expert support (who can input signals?)
- Signal editing/deletion after creation
- Subscriber management UI beyond basics
- Analytics beyond delivery tracking
- Mobile-friendly admin interface
