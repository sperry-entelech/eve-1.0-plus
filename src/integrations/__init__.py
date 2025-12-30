"""
External service integrations.

Currently:
- Stripe: Payment processing

Future (Tier 2):
- MCP: Polymarket data feeds
"""

from .stripe_client import StripeClient

__all__ = ["StripeClient"]
