# Tier 1 Specification: Signal Bot MVP

This is what we're building first. A working signal delivery system with manual input.

## User Stories

### As a Subscriber

- I can pay for a subscription via a Stripe checkout link
- Once paid, I get access to the Discord channel or Telegram group
- I receive signals when experts post them
- I can see my subscription status with a `/status` command
- I can cancel my subscription (handled by Stripe customer portal)

### As an Expert/Admin

- I can log into an admin interface
- I can create a new signal with: market, pick, odds, confidence, optional reasoning
- I can see a list of pending and delivered signals
- I can see basic stats (signals sent today, active subscribers)
- I receive alerts when delivery fails

### As the System

- I validate signals before accepting them
- I queue signals for delivery
- I format signals appropriately for each platform
- I track delivery status and retry failures
- I handle subscription lifecycle (new, active, cancelled)

## Signal Lifecycle

```
INPUT → VALIDATE → SAVE → QUEUE → FORMAT → DELIVER → CONFIRM
  │         │        │       │        │        │         │
  │         ▼        ▼       ▼        ▼        ▼         ▼
  │      Reject   Store    Pick    Discord   Post    Update
  │      if bad   in DB    next    /Telegram  it     status
  │                        signal   format
  ▼
Admin
Interface
```

### 1. Input

Expert fills out form:
- **Market** (required): dropdown or free text. "NFL", "NBA", "Polymarket", etc.
- **Pick** (required): the actual bet. "Chiefs -3.5", "Yes on Trump wins"
- **Odds** (required): decimal format. 1.91, 2.10, etc.
- **Confidence** (required): High / Medium / Low
- **Stake Suggestion** (optional): 1-5 units
- **Reasoning** (optional): why this pick
- **Expires At** (optional): when signal is no longer valid

### 2. Validate

Check:
- All required fields present
- Odds are positive numbers
- Confidence is valid enum
- Stake is 1-5 if provided
- Expiration is in the future if provided

If validation fails, show error and don't save.

### 3. Save

Insert into `signals` table with `status = 'pending'`.

### 4. Queue

Background job runs every 5 seconds:
1. Query for `status = 'pending'` signals, oldest first
2. For each signal, spawn delivery job
3. Mark as `status = 'delivering'`

### 5. Format

Transform signal object into platform-specific message:

**Discord format:**
```
🎯 **NFL** | Chiefs vs Ravens

**Pick:** Chiefs -3.5
**Odds:** 1.91 (-110)
**Confidence:** 🔥 High
**Stake:** 2 units

> Line moved from -2.5 overnight. Sharps are on Kansas City.

⏰ Expires: 6:00 PM ET
```

**Telegram format:**
```
🎯 NFL | Chiefs vs Ravens

Pick: Chiefs -3.5
Odds: 1.91 (-110)
Confidence: 🔥 High
Stake: 2 units

Line moved from -2.5 overnight. Sharps are on Kansas City.

⏰ Expires: 6:00 PM ET
```

(Telegram uses less markdown because formatting is more limited)

### 6. Deliver

Discord:
```python
channel = bot.get_channel(SIGNALS_CHANNEL_ID)
message = await channel.send(formatted_signal)
return message.id  # for tracking
```

Telegram:
```python
message = await bot.send_message(
    chat_id=SIGNALS_CHAT_ID,
    text=formatted_signal,
    parse_mode='HTML'
)
return message.message_id
```

### 7. Confirm

On success:
- Update `status = 'delivered'`
- Store message IDs for reference
- Log delivery timestamp

On failure:
- Increment retry count
- Schedule retry with exponential backoff
- After 10 retries over 1 hour, mark `status = 'failed'`
- Alert admin

## Database Schema

```sql
-- Signals table
CREATE TABLE signals (
    id TEXT PRIMARY KEY,            -- UUID
    market TEXT NOT NULL,           -- "NFL", "Polymarket", etc.
    pick TEXT NOT NULL,             -- "Chiefs -3.5"
    odds REAL NOT NULL,             -- 1.91
    confidence TEXT NOT NULL,       -- "high", "medium", "low"
    stake_suggestion REAL,          -- 1-5 or null
    reasoning TEXT,                 -- optional explanation
    created_at TIMESTAMP NOT NULL,
    expires_at TIMESTAMP,
    status TEXT NOT NULL,           -- "pending", "delivering", "delivered", "failed"
    discord_message_id TEXT,        -- for tracking
    telegram_message_id TEXT,
    delivered_at TIMESTAMP,
    retry_count INTEGER DEFAULT 0,
    created_by TEXT                 -- admin user ID
);

-- Subscribers table
CREATE TABLE subscribers (
    id TEXT PRIMARY KEY,            -- UUID
    email TEXT UNIQUE NOT NULL,
    stripe_customer_id TEXT UNIQUE,
    stripe_subscription_id TEXT,
    status TEXT NOT NULL,           -- "trial", "active", "cancelled", "churned", "banned"
    discord_user_id TEXT,           -- if using Discord
    telegram_user_id TEXT,          -- if using Telegram
    subscribed_at TIMESTAMP,
    cancelled_at TIMESTAMP,
    created_at TIMESTAMP NOT NULL
);

-- Delivery log for debugging
CREATE TABLE delivery_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    signal_id TEXT NOT NULL,
    platform TEXT NOT NULL,         -- "discord", "telegram"
    status TEXT NOT NULL,           -- "success", "failure"
    error_message TEXT,
    attempted_at TIMESTAMP NOT NULL,
    FOREIGN KEY (signal_id) REFERENCES signals(id)
);

-- Indexes
CREATE INDEX idx_signals_status ON signals(status);
CREATE INDEX idx_signals_created ON signals(created_at);
CREATE INDEX idx_subscribers_status ON subscribers(status);
CREATE INDEX idx_subscribers_stripe ON subscribers(stripe_customer_id);
```

## API Endpoints

Not a REST API per se - this is a monolith with internal function calls. But documenting the interfaces:

### Admin Interface (Web)

```
GET  /admin                  → Dashboard (recent signals, subscriber count)
GET  /admin/signals          → List all signals
POST /admin/signals          → Create new signal
GET  /admin/signals/:id      → View signal details
GET  /admin/subscribers      → List subscribers
POST /admin/login            → Authenticate
POST /admin/logout           → End session
```

### Bot Commands

**Discord:**
```
/status    → Show your subscription status
/help      → List available commands
/subscribe → Get subscription link
```

**Telegram:**
```
/status    → Show your subscription status
/help      → List available commands
/start     → Initial bot interaction
```

### Stripe Webhooks

```
POST /webhooks/stripe        → Handle Stripe events
```

Events we care about:
- `checkout.session.completed` → New subscription
- `customer.subscription.updated` → Plan changes
- `customer.subscription.deleted` → Cancellation
- `invoice.payment_failed` → Payment issues

## Subscription States

```
         ┌──────────┐
         │   New    │
         └────┬─────┘
              │ Stripe checkout
              ▼
         ┌──────────┐
    ┌────│  Trial   │ (optional, 7 days)
    │    └────┬─────┘
    │         │ Trial ends or
    │         │ converts early
    │         ▼
    │    ┌──────────┐
    │    │  Active  │◀──────────┐
    │    └────┬─────┘           │
    │         │                 │
    │    Payment│failed    Payment│succeeds
    │         ▼                 │
    │    ┌──────────┐          │
    │    │  Past    │──────────┘
    │    │   Due    │
    │    └────┬─────┘
    │         │ 3 failed payments
    │         ▼
    │    ┌──────────┐
    │    │ Churned  │
    │    └──────────┘
    │
    │ Cancels
    ▼
┌──────────┐
│Cancelled │
└──────────┘

┌──────────┐
│  Banned  │ (manual, for abuse)
└──────────┘
```

## Error Handling

### Platform Outages

| Scenario | Action |
|----------|--------|
| Discord API down | Queue signals, retry every 30s, alert after 10 min |
| Telegram API down | Same as Discord |
| Both down | Same handling, independent queues |

### Payment Issues

| Scenario | Action |
|----------|--------|
| Webhook fails | Stripe retries, log all attempts |
| Payment fails | Keep access for 3 days, send reminder |
| Subscription deleted | Revoke access immediately |

### Signal Issues

| Scenario | Action |
|----------|--------|
| Invalid signal format | Reject at input, show error |
| Expired signal | Don't deliver, mark as expired |
| Duplicate signal | Dedupe on (market + pick + created within 1 hour) |

## Rate Limits

- Signal creation: Max 20 per hour (prevent spam if account compromised)
- Bot commands: 1 per user per 5 seconds
- Webhook endpoint: Trust Stripe's rate limiting
- Admin login: 5 attempts per 15 minutes per IP

## Abuse Prevention

- Signals are only visible in gated channels (subscriber-only)
- Discord role automatically assigned/removed based on subscription
- Telegram group is private, invite links are per-subscriber
- Screenshot prevention: Not technically possible, but we timestamp signals so leaks are traceable
- Ban capability: Admin can ban subscribers, removes access immediately

## MVP Scope Boundaries

**In scope:**
- Single admin user
- One Discord server + one Telegram group
- Manual signal input only
- Stripe for payments
- Basic delivery tracking

**Out of scope for MVP:**
- Multiple experts/admins
- Multiple Discord servers
- Signal editing after creation
- Mobile-optimized admin
- Analytics dashboard
- Referral/affiliate system
- Free tier with limited signals

## Success Metrics

How we know MVP is working:
- 95%+ signal delivery success rate
- < 5 second average delivery latency
- Zero missed signals due to bugs (outages are different)
- Subscribers can successfully pay and get access
- We can see what signals were sent and when
