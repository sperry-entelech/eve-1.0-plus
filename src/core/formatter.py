"""
Signal formatting for different platforms.

Each platform has different formatting capabilities:
- Discord: Markdown with custom emoji
- Telegram: HTML subset

This module provides consistent formatting across platforms.
"""

from dataclasses import dataclass
from typing import Optional

from .signal import Signal, Confidence, decimal_to_american


@dataclass
class FormatterConfig:
    """Configuration for signal formatting."""

    # Include reasoning in output
    include_reasoning: bool = True

    # Show expiration time
    show_expiration: bool = True

    # Timezone for displaying times
    timezone: str = "US/Eastern"


class Formatter:
    """
    Formats signals for delivery to different platforms.

    This is separated from the Signal class to allow different
    formatting configurations and to keep Signal focused on data.
    """

    def __init__(self, config: Optional[FormatterConfig] = None):
        self.config = config or FormatterConfig()

    def format_discord(self, signal: Signal) -> str:
        """
        Format signal for Discord.

        Discord supports:
        - Markdown (**bold**, *italic*, etc.)
        - Code blocks
        - Quote blocks (>)
        - Custom emoji
        - Mentions

        Returns:
            Formatted string ready for Discord posting
        """
        lines = []

        # Header with market
        lines.append(f"🎯 **{signal.market}**")
        lines.append("")

        # Pick and odds
        american = decimal_to_american(signal.odds)
        lines.append(f"**Pick:** {signal.pick}")
        lines.append(f"**Odds:** {signal.odds:.2f} ({american})")

        # Confidence with emoji
        confidence_emoji = self._confidence_emoji(signal.confidence)
        lines.append(f"**Confidence:** {confidence_emoji} {signal.confidence.value.title()}")

        # Stake if present
        if signal.stake_suggestion:
            lines.append(f"**Stake:** {signal.stake_suggestion:.0f} unit{'s' if signal.stake_suggestion > 1 else ''}")

        # Reasoning in quote block
        if signal.reasoning and self.config.include_reasoning:
            lines.append("")
            lines.append(f"> {signal.reasoning}")

        # Expiration warning
        if signal.expires_at and self.config.show_expiration:
            # TODO: Format expiration time in configured timezone
            lines.append("")
            lines.append(f"⏰ Expires: {signal.expires_at.strftime('%I:%M %p ET')}")

        return "\n".join(lines)

    def format_telegram(self, signal: Signal) -> str:
        """
        Format signal for Telegram.

        Telegram supports HTML with:
        - <b>bold</b>
        - <i>italic</i>
        - <code>monospace</code>
        - <a href="">links</a>
        - Limited other tags

        Returns:
            HTML-formatted string for Telegram (parse_mode='HTML')
        """
        lines = []

        # Header
        lines.append(f"🎯 <b>{self._escape_html(signal.market)}</b>")
        lines.append("")

        # Pick and odds
        american = decimal_to_american(signal.odds)
        lines.append(f"<b>Pick:</b> {self._escape_html(signal.pick)}")
        lines.append(f"<b>Odds:</b> {signal.odds:.2f} ({american})")

        # Confidence
        confidence_emoji = self._confidence_emoji(signal.confidence)
        lines.append(f"<b>Confidence:</b> {confidence_emoji} {signal.confidence.value.title()}")

        # Stake
        if signal.stake_suggestion:
            lines.append(f"<b>Stake:</b> {signal.stake_suggestion:.0f} unit{'s' if signal.stake_suggestion > 1 else ''}")

        # Reasoning (no quote blocks in Telegram, use italic)
        if signal.reasoning and self.config.include_reasoning:
            lines.append("")
            lines.append(f"<i>{self._escape_html(signal.reasoning)}</i>")

        # Expiration
        if signal.expires_at and self.config.show_expiration:
            lines.append("")
            lines.append(f"⏰ Expires: {signal.expires_at.strftime('%I:%M %p ET')}")

        return "\n".join(lines)

    def _confidence_emoji(self, confidence: Confidence) -> str:
        """Get emoji for confidence level."""
        mapping = {
            Confidence.HIGH: "🔥",
            Confidence.MEDIUM: "✅",
            Confidence.LOW: "⚠️",
        }
        return mapping.get(confidence, "")

    def _escape_html(self, text: str) -> str:
        """Escape HTML special characters for Telegram."""
        return (
            text
            .replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
        )


# Convenience functions for quick formatting
def format_for_discord(signal: Signal) -> str:
    """Format a signal for Discord with default config."""
    return Formatter().format_discord(signal)


def format_for_telegram(signal: Signal) -> str:
    """Format a signal for Telegram with default config."""
    return Formatter().format_telegram(signal)
