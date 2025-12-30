"""
Signal processing and formatting.

Takes raw expert input and transforms it into
deliverable signal objects for various platforms.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from enum import Enum
import uuid


class Confidence(str, Enum):
    """Signal confidence levels."""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class SignalStatus(str, Enum):
    """Lifecycle status of a signal."""
    PENDING = "pending"
    DELIVERING = "delivering"
    DELIVERED = "delivered"
    FAILED = "failed"
    EXPIRED = "expired"


@dataclass
class Signal:
    """
    A betting signal ready for delivery.

    This is the core data model. Everything else in the system
    operates on Signal objects.

    Attributes:
        id: Unique identifier (UUID)
        market: What market this is for (e.g., "NFL", "Polymarket:election")
        pick: The actual bet recommendation
        odds: Decimal odds at time of signal creation
        confidence: Expert's confidence level
        stake_suggestion: Recommended bet size in units (1-5)
        reasoning: Why this pick was made (optional, for premium)
        created_at: When the signal was created
        expires_at: When the signal is no longer valid
        status: Current lifecycle status
        discord_message_id: Tracking ID after Discord delivery
        telegram_message_id: Tracking ID after Telegram delivery
        delivered_at: When signal was successfully delivered
        retry_count: Number of delivery attempts
        created_by: Admin user who created this signal
    """

    market: str
    pick: str
    odds: float
    confidence: Confidence
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    stake_suggestion: Optional[float] = None
    reasoning: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.utcnow)
    expires_at: Optional[datetime] = None
    status: SignalStatus = SignalStatus.PENDING
    discord_message_id: Optional[str] = None
    telegram_message_id: Optional[str] = None
    delivered_at: Optional[datetime] = None
    retry_count: int = 0
    created_by: Optional[str] = None

    def validate(self) -> list[str]:
        """
        Validate signal fields.

        Returns:
            List of validation error messages. Empty if valid.
        """
        errors = []

        if not self.market or not self.market.strip():
            errors.append("Market is required")

        if not self.pick or not self.pick.strip():
            errors.append("Pick is required")

        if self.odds <= 0:
            errors.append("Odds must be positive")

        if self.odds < 1.01:
            errors.append("Odds must be at least 1.01 (1% implied probability)")

        if self.stake_suggestion is not None:
            if not 1 <= self.stake_suggestion <= 5:
                errors.append("Stake suggestion must be between 1 and 5 units")

        if self.expires_at and self.expires_at <= datetime.utcnow():
            errors.append("Expiration must be in the future")

        return errors

    def is_valid(self) -> bool:
        """Check if signal passes validation."""
        return len(self.validate()) == 0

    def is_expired(self) -> bool:
        """Check if signal has expired."""
        if self.expires_at is None:
            return False
        return datetime.utcnow() > self.expires_at

    def format_for_discord(self) -> str:
        """
        Format signal for Discord delivery.

        Returns Discord-flavored markdown with emoji and formatting.
        """
        # TODO: Implement Discord-specific formatting
        # Should include:
        # - Market and matchup
        # - Pick with emphasis
        # - Odds in both decimal and American
        # - Confidence with emoji indicator
        # - Stake suggestion if present
        # - Reasoning in quote block if present
        # - Expiration warning if soon
        raise NotImplementedError("Discord formatting not yet implemented")

    def format_for_telegram(self) -> str:
        """
        Format signal for Telegram delivery.

        Returns HTML-formatted message (Telegram's parse_mode='HTML').
        """
        # TODO: Implement Telegram-specific formatting
        # Similar to Discord but with HTML instead of markdown
        # Telegram has more limited formatting options
        raise NotImplementedError("Telegram formatting not yet implemented")

    def to_dict(self) -> dict:
        """Convert signal to dictionary for storage/serialization."""
        return {
            "id": self.id,
            "market": self.market,
            "pick": self.pick,
            "odds": self.odds,
            "confidence": self.confidence.value,
            "stake_suggestion": self.stake_suggestion,
            "reasoning": self.reasoning,
            "created_at": self.created_at.isoformat(),
            "expires_at": self.expires_at.isoformat() if self.expires_at else None,
            "status": self.status.value,
            "discord_message_id": self.discord_message_id,
            "telegram_message_id": self.telegram_message_id,
            "delivered_at": self.delivered_at.isoformat() if self.delivered_at else None,
            "retry_count": self.retry_count,
            "created_by": self.created_by,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Signal":
        """Create signal from dictionary."""
        # TODO: Implement deserialization
        # Need to handle datetime parsing and enum conversion
        raise NotImplementedError("Deserialization not yet implemented")


def decimal_to_american(decimal_odds: float) -> str:
    """
    Convert decimal odds to American format.

    Examples:
        1.91 -> -110
        2.50 -> +150
        1.50 -> -200
    """
    if decimal_odds >= 2.0:
        american = (decimal_odds - 1) * 100
        return f"+{int(american)}"
    else:
        american = -100 / (decimal_odds - 1)
        return str(int(american))


def american_to_decimal(american_odds: int) -> float:
    """
    Convert American odds to decimal format.

    Examples:
        -110 -> 1.91
        +150 -> 2.50
        -200 -> 1.50
    """
    if american_odds > 0:
        return (american_odds / 100) + 1
    else:
        return (100 / abs(american_odds)) + 1
