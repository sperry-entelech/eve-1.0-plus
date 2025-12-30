# Honest Status

What's actually done, what's specced, and what's still fuzzy.

Last updated: 2025-01

## What's Built

Nothing yet. This repo is freshly scaffolded.

The code files in `src/` are stubs with docstrings and TODOs. They compile (import without errors) but don't do anything.

## What's Specced and Ready to Build

These have detailed specifications. A competent developer could build from them:

**Signal Bot (Tier 1)**
- Signal data model and lifecycle
- Discord and Telegram message formatting
- Queue-based delivery system
- Database schema (SQLite)
- Admin interface endpoints
- Stripe subscription flow
- Error handling and retry logic

**Documentation:**
- [TIER1-SPEC.md](TIER1-SPEC.md) - full specification
- [ARCHITECTURE.md](ARCHITECTURE.md) - system design

## What's High-Level Only

These have direction but lack implementation details:

**Agentic System (Tier 2)**
- We know MCP is the approach
- We've identified candidate MCP servers
- We have a conceptual architecture
- We don't have detailed specs yet

**Documentation:**
- [TIER2-ROADMAP.md](TIER2-ROADMAP.md) - direction only

## What's Still Being Figured Out

Things we haven't decided:

1. **Admin authentication**
   - Password for MVP is fine, but what's the upgrade path?
   - OAuth? Magic links? Something else?

2. **Multi-expert support**
   - How do we handle multiple people inputting signals?
   - Do they see each other's signals?
   - Approval workflow?

3. **Signal analytics**
   - What metrics do we track?
   - How do we calculate win rate fairly?
   - Public track record or private?

4. **Pricing model**
   - Monthly subscription is default
   - Annual with discount?
   - Lifetime access?
   - Tiered access (basic vs premium signals)?

5. **Legal structure**
   - Where do we incorporate?
   - What disclaimers do we need?
   - Do we need a gaming license?

6. **Platform risk**
   - What if Discord bans the bot?
   - What if Stripe drops us?
   - Backup plans?

## What We Need Help With

If you're reading this and want to contribute:

**Immediate needs:**
- Someone who's built Discord bots with role management
- Someone who's integrated Stripe subscriptions
- Someone who knows the sports betting/prediction market space

**Later needs:**
- DevOps for scaling beyond single server
- Legal expertise for betting regulations
- AI/ML for Tier 2 signal generation

**How to help:**
- Open an issue with your idea
- Or just start building and submit a PR
- Or reach out directly (contact info TBD)

## Timeline

Very rough:

- **Jan 2025:** Repo setup, specs finalized (you are here)
- **Feb 2025:** Core signal system, basic admin
- **Mar 2025:** Bot delivery, Stripe integration
- **Apr 2025:** Alpha testing with small group
- **May 2025:** Public beta
- **Beyond:** Tier 2 exploration

This timeline assumes we're actually working on it, which depends on validating that people want this.

## Why We're Being This Honest

Because we've seen too many repos with impressive READMEs and empty src folders. Or "coming soon" that never comes.

If you're evaluating whether to use or contribute to Eve, you deserve to know where things actually stand.

We'll update this file as we make progress.
