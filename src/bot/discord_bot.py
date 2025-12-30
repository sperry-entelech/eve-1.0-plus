"""
Discord bot for signal delivery.

Uses discord.py library. Handles:
- Posting signals to configured channels
- Subscriber commands (/status, /help)
- Role management for access control
"""

import os
import logging
from typing import Optional

# discord.py imports - will fail until installed
try:
    import discord
    from discord.ext import commands
    from discord import app_commands
except ImportError:
    discord = None
    commands = None
    app_commands = None

from ..core.signal import Signal
from ..core.formatter import format_for_discord

logger = logging.getLogger(__name__)


class DiscordBot:
    """
    Discord bot for Eve signal delivery.

    Usage:
        bot = DiscordBot(
            token="your_token",
            signals_channel_id=123456789,
            subscriber_role_id=987654321
        )
        await bot.start()

    The bot posts signals to the configured channel and responds
    to slash commands for subscriber management.
    """

    def __init__(
        self,
        token: Optional[str] = None,
        signals_channel_id: Optional[int] = None,
        subscriber_role_id: Optional[int] = None,
    ):
        """
        Initialize Discord bot.

        Args:
            token: Discord bot token. Defaults to DISCORD_TOKEN env var.
            signals_channel_id: Channel to post signals. Defaults to env var.
            subscriber_role_id: Role that grants signal access. Defaults to env var.
        """
        if discord is None:
            raise ImportError("discord.py is not installed. Run: pip install discord.py")

        self.token = token or os.getenv("DISCORD_TOKEN")
        self.signals_channel_id = signals_channel_id or int(
            os.getenv("DISCORD_SIGNALS_CHANNEL_ID", "0")
        )
        self.subscriber_role_id = subscriber_role_id or int(
            os.getenv("DISCORD_SUBSCRIBER_ROLE_ID", "0")
        )

        if not self.token:
            raise ValueError("Discord token is required")

        # Set up intents
        intents = discord.Intents.default()
        intents.message_content = True
        intents.members = True

        # Create bot instance
        self.bot = commands.Bot(command_prefix="!", intents=intents)
        self._setup_events()
        self._setup_commands()

    def _setup_events(self) -> None:
        """Set up bot event handlers."""

        @self.bot.event
        async def on_ready():
            logger.info(f"Discord bot logged in as {self.bot.user}")
            # Sync slash commands
            try:
                synced = await self.bot.tree.sync()
                logger.info(f"Synced {len(synced)} slash commands")
            except Exception as e:
                logger.error(f"Failed to sync commands: {e}")

        @self.bot.event
        async def on_error(event, *args, **kwargs):
            logger.error(f"Discord error in {event}: {args}")

    def _setup_commands(self) -> None:
        """Set up slash commands."""

        @self.bot.tree.command(name="status", description="Check your subscription status")
        async def status(interaction: discord.Interaction):
            """Check subscription status."""
            # TODO: Look up user's subscription status
            # For now, check if they have the subscriber role
            member = interaction.user
            if isinstance(member, discord.Member):
                has_role = any(r.id == self.subscriber_role_id for r in member.roles)
                if has_role:
                    await interaction.response.send_message(
                        "✅ Your subscription is active!",
                        ephemeral=True
                    )
                else:
                    await interaction.response.send_message(
                        "❌ You don't have an active subscription. "
                        "Use /subscribe to get access.",
                        ephemeral=True
                    )
            else:
                await interaction.response.send_message(
                    "Couldn't check your status. Please try again.",
                    ephemeral=True
                )

        @self.bot.tree.command(name="subscribe", description="Get subscription link")
        async def subscribe(interaction: discord.Interaction):
            """Get subscription link."""
            # TODO: Generate personalized Stripe checkout link
            await interaction.response.send_message(
                "🔗 Subscribe here: [link coming soon]\n\n"
                "After payment, you'll automatically get access to signals.",
                ephemeral=True
            )

        @self.bot.tree.command(name="help", description="Show available commands")
        async def help_command(interaction: discord.Interaction):
            """Show help information."""
            help_text = """
**Eve Signal Bot Commands**

`/status` - Check your subscription status
`/subscribe` - Get the subscription link
`/help` - Show this message

**About Signals**
Signals are posted in the #signals channel (subscriber-only).
Each signal includes: pick, odds, confidence level, and optional reasoning.

Questions? Contact the admin.
            """
            await interaction.response.send_message(help_text.strip(), ephemeral=True)

    async def start(self) -> None:
        """Start the Discord bot."""
        logger.info("Starting Discord bot...")
        await self.bot.start(self.token)

    async def close(self) -> None:
        """Gracefully shut down the bot."""
        logger.info("Shutting down Discord bot...")
        await self.bot.close()

    async def post_signal(self, signal: Signal) -> str:
        """
        Post a signal to the signals channel.

        Args:
            signal: The signal to post

        Returns:
            Message ID of the posted signal

        Raises:
            RuntimeError: If posting fails
        """
        channel = self.bot.get_channel(self.signals_channel_id)
        if channel is None:
            raise RuntimeError(f"Channel {self.signals_channel_id} not found")

        formatted = format_for_discord(signal)

        try:
            message = await channel.send(formatted)
            logger.info(f"Posted signal {signal.id} to Discord: {message.id}")
            return str(message.id)
        except Exception as e:
            logger.error(f"Failed to post signal {signal.id}: {e}")
            raise RuntimeError(f"Failed to post signal: {e}")

    async def grant_access(self, user_id: int) -> bool:
        """
        Grant subscriber role to a user.

        Args:
            user_id: Discord user ID

        Returns:
            True if successful, False otherwise
        """
        # TODO: Implement
        # 1. Get guild (server) - need to know which one
        # 2. Get member by user_id
        # 3. Add subscriber role
        # 4. Log action
        raise NotImplementedError("Access granting not yet implemented")

    async def revoke_access(self, user_id: int) -> bool:
        """
        Revoke subscriber role from a user.

        Args:
            user_id: Discord user ID

        Returns:
            True if successful, False otherwise
        """
        # TODO: Implement
        raise NotImplementedError("Access revocation not yet implemented")


# Main entry point for running just the Discord bot
async def main():
    """Run the Discord bot standalone."""
    import asyncio

    logging.basicConfig(level=logging.INFO)

    bot = DiscordBot()
    try:
        await bot.start()
    except KeyboardInterrupt:
        await bot.close()


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
