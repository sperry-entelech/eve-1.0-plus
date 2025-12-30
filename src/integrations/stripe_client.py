"""
Stripe integration for subscription management.

Handles:
- Creating checkout sessions
- Managing customer portal
- Subscription lifecycle
"""

import os
import logging
from dataclasses import dataclass
from typing import Optional

try:
    import stripe
except ImportError:
    stripe = None

logger = logging.getLogger(__name__)


@dataclass
class StripeConfig:
    """Configuration for Stripe integration."""

    # API key (required)
    secret_key: str

    # Product and price IDs for subscriptions
    monthly_price_id: str
    annual_price_id: Optional[str] = None

    # URLs for checkout flow
    success_url: str = "https://example.com/success"
    cancel_url: str = "https://example.com/cancel"

    # Trial period (days)
    trial_days: int = 0


class StripeClient:
    """
    Client for Stripe operations.

    Usage:
        client = StripeClient(StripeConfig(
            secret_key="sk_...",
            monthly_price_id="price_...",
        ))

        # Create checkout session
        url = client.create_checkout_session(
            customer_email="user@example.com",
            price_id=config.monthly_price_id
        )

        # User visits URL, completes payment
        # Webhook fires, we handle it in webhooks.py
    """

    def __init__(self, config: Optional[StripeConfig] = None):
        """
        Initialize Stripe client.

        Args:
            config: Stripe configuration. If not provided, reads from env vars.
        """
        if stripe is None:
            raise ImportError("stripe is not installed. Run: pip install stripe")

        if config:
            self.config = config
        else:
            # Load from environment
            self.config = StripeConfig(
                secret_key=os.getenv("STRIPE_SECRET_KEY", ""),
                monthly_price_id=os.getenv("STRIPE_MONTHLY_PRICE_ID", ""),
                annual_price_id=os.getenv("STRIPE_ANNUAL_PRICE_ID"),
                success_url=os.getenv("STRIPE_SUCCESS_URL", "https://example.com/success"),
                cancel_url=os.getenv("STRIPE_CANCEL_URL", "https://example.com/cancel"),
                trial_days=int(os.getenv("STRIPE_TRIAL_DAYS", "0")),
            )

        if not self.config.secret_key:
            raise ValueError("Stripe secret key is required")

        stripe.api_key = self.config.secret_key
        logger.info("Stripe client initialized")

    def create_checkout_session(
        self,
        customer_email: str,
        price_id: Optional[str] = None,
        metadata: Optional[dict] = None,
    ) -> str:
        """
        Create a Stripe checkout session.

        Args:
            customer_email: Customer's email
            price_id: Stripe price ID. Defaults to monthly price.
            metadata: Additional metadata to store with subscription

        Returns:
            Checkout URL for the customer to visit
        """
        price = price_id or self.config.monthly_price_id

        session_params = {
            "mode": "subscription",
            "customer_email": customer_email,
            "line_items": [{"price": price, "quantity": 1}],
            "success_url": self.config.success_url,
            "cancel_url": self.config.cancel_url,
        }

        if metadata:
            session_params["metadata"] = metadata
            session_params["subscription_data"] = {"metadata": metadata}

        if self.config.trial_days > 0:
            session_params["subscription_data"] = session_params.get("subscription_data", {})
            session_params["subscription_data"]["trial_period_days"] = self.config.trial_days

        session = stripe.checkout.Session.create(**session_params)
        logger.info(f"Created checkout session for {customer_email}: {session.id}")

        return session.url

    def create_customer_portal_session(self, customer_id: str) -> str:
        """
        Create a customer portal session for managing subscription.

        Args:
            customer_id: Stripe customer ID

        Returns:
            Portal URL for the customer to visit
        """
        session = stripe.billing_portal.Session.create(
            customer=customer_id,
            return_url=self.config.success_url,
        )
        return session.url

    def get_customer(self, customer_id: str) -> dict:
        """
        Get customer details.

        Args:
            customer_id: Stripe customer ID

        Returns:
            Customer object
        """
        return stripe.Customer.retrieve(customer_id)

    def get_subscription(self, subscription_id: str) -> dict:
        """
        Get subscription details.

        Args:
            subscription_id: Stripe subscription ID

        Returns:
            Subscription object
        """
        return stripe.Subscription.retrieve(subscription_id)

    def cancel_subscription(self, subscription_id: str, immediate: bool = False) -> dict:
        """
        Cancel a subscription.

        Args:
            subscription_id: Stripe subscription ID
            immediate: If True, cancel immediately. Otherwise, cancel at period end.

        Returns:
            Updated subscription object
        """
        if immediate:
            subscription = stripe.Subscription.delete(subscription_id)
        else:
            subscription = stripe.Subscription.modify(
                subscription_id,
                cancel_at_period_end=True
            )

        logger.info(f"Cancelled subscription {subscription_id} (immediate={immediate})")
        return subscription

    def list_subscriptions(self, customer_id: str) -> list:
        """
        List all subscriptions for a customer.

        Args:
            customer_id: Stripe customer ID

        Returns:
            List of subscription objects
        """
        subscriptions = stripe.Subscription.list(customer=customer_id)
        return subscriptions.data
