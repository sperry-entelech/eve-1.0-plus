# Contributing to Eve 1

Thanks for your interest in contributing. Here's how to get involved.

## What We Need Help With

**Right now:**
- Discord bot experience (role management, slash commands)
- Stripe subscription integration
- Someone who knows the sports betting space

**Soon:**
- Frontend for admin interface (currently bare HTML)
- Testing infrastructure
- Documentation improvements

**Later:**
- MCP integration for Tier 2
- DevOps for scaling

## Getting Started

1. Fork and clone the repo
2. Run `./scripts/setup.sh`
3. Make your changes on a branch
4. Submit a PR

## Code Style

We use:
- `black` for formatting
- `ruff` for linting
- Type hints where practical

Run before committing:
```bash
black src/
ruff check src/
```

## Pull Requests

- One feature per PR
- Include tests if adding functionality
- Update docs if changing behavior
- Write a clear description of what and why

## Issues

Before opening an issue:
- Check existing issues first
- For bugs: include Python version, OS, and steps to reproduce
- For features: explain the use case, not just the solution

## Questions

If you're not sure about something, open an issue to discuss before writing code. Saves everyone time.

## Code of Conduct

Be respectful. We're all here to build something useful.
