"""
Webhook handlers for external services.

Currently handles:
- Stripe subscription events
"""

import os
import logging

try:
    from flask import Blueprint, request, jsonify
except ImportError:
    Blueprint = None

try:
    import stripe
except ImportError:
    stripe = None

from ..core.db import Database, SubscriberRepository

logger = logging.getLogger(__name__)

webhook_bp = Blueprint("webhooks", __name__, url_prefix="/webhooks") if Blueprint else None


def verify_stripe_signature(payload: bytes, signature: str) -> dict:
    """
    Verify Stripe webhook signature and return event.

    Args:
        payload: Raw request body
        signature: Stripe-Signature header

    Returns:
        Stripe event object

    Raises:
        ValueError: If signature verification fails
    """
    if stripe is None:
        raise ImportError("stripe is not installed. Run: pip install stripe")

    webhook_secret = os.getenv("STRIPE_WEBHOOK_SECRET")
    if not webhook_secret:
        raise ValueError("STRIPE_WEBHOOK_SECRET not configured")

    try:
        event = stripe.Webhook.construct_event(
            payload, signature, webhook_secret
        )
        return event
    except stripe.error.SignatureVerificationError:
        raise ValueError("Invalid signature")


@webhook_bp.route("/stripe", methods=["POST"])
def stripe_webhook():
    """
    Handle Stripe webhook events.

    Events we care about:
    - checkout.session.completed: New subscription
    - customer.subscription.updated: Plan changes
    - customer.subscription.deleted: Cancellation
    - invoice.payment_failed: Payment issues
    """
    payload = request.get_data()
    signature = request.headers.get("Stripe-Signature")

    try:
        event = verify_stripe_signature(payload, signature)
    except ValueError as e:
        logger.warning(f"Webhook signature verification failed: {e}")
        return jsonify({"error": "Invalid signature"}), 400

    event_type = event["type"]
    data = event["data"]["object"]

    logger.info(f"Received Stripe event: {event_type}")

    try:
        if event_type == "checkout.session.completed":
            handle_checkout_completed(data)
        elif event_type == "customer.subscription.updated":
            handle_subscription_updated(data)
        elif event_type == "customer.subscription.deleted":
            handle_subscription_deleted(data)
        elif event_type == "invoice.payment_failed":
            handle_payment_failed(data)
        else:
            logger.debug(f"Unhandled event type: {event_type}")

        return jsonify({"status": "ok"}), 200

    except Exception as e:
        logger.error(f"Error handling webhook: {e}")
        # Return 200 anyway to prevent Stripe from retrying
        # We'll handle the error internally
        return jsonify({"status": "error", "message": str(e)}), 200


def handle_checkout_completed(session: dict) -> None:
    """
    Handle successful checkout.

    This fires when a new customer completes payment.

    Args:
        session: Stripe checkout session object
    """
    customer_id = session.get("customer")
    subscription_id = session.get("subscription")
    customer_email = session.get("customer_email")

    logger.info(f"New subscription: {customer_email} ({customer_id})")

    # TODO: Create or update subscriber record
    # TODO: Grant access (Discord role, Telegram invite)
    # TODO: Send welcome email

    raise NotImplementedError("Checkout handling not yet implemented")


def handle_subscription_updated(subscription: dict) -> None:
    """
    Handle subscription update.

    This fires when subscription status changes (trial -> active, etc.)

    Args:
        subscription: Stripe subscription object
    """
    customer_id = subscription.get("customer")
    status = subscription.get("status")

    logger.info(f"Subscription updated: {customer_id} -> {status}")

    # TODO: Update subscriber status in database
    # TODO: Handle downgrades/upgrades if we have tiers

    raise NotImplementedError("Subscription update handling not yet implemented")


def handle_subscription_deleted(subscription: dict) -> None:
    """
    Handle subscription cancellation.

    This fires when subscription is cancelled or expires.

    Args:
        subscription: Stripe subscription object
    """
    customer_id = subscription.get("customer")

    logger.info(f"Subscription cancelled: {customer_id}")

    # TODO: Update subscriber status to 'cancelled'
    # TODO: Revoke access (Discord role, Telegram kick)
    # TODO: Send cancellation email

    raise NotImplementedError("Subscription deletion handling not yet implemented")


def handle_payment_failed(invoice: dict) -> None:
    """
    Handle failed payment.

    This fires when a subscription payment fails.

    Args:
        invoice: Stripe invoice object
    """
    customer_id = invoice.get("customer")
    attempt_count = invoice.get("attempt_count", 1)

    logger.warning(f"Payment failed for {customer_id}, attempt {attempt_count}")

    # TODO: Update subscriber status to 'past_due'
    # TODO: Send payment failed email
    # TODO: If attempt_count > 3, consider revoking access

    raise NotImplementedError("Payment failure handling not yet implemented")
