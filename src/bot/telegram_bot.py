"""
Telegram bot for signal delivery.

Uses python-telegram-bot library. Handles:
- Posting signals to configured channels/groups
- Subscriber commands (/status, /help, /start)
- Invite link management for access control
"""

import os
import logging
from typing import Optional

# python-telegram-bot imports - will fail until installed
try:
    from telegram import Update, Bot
    from telegram.ext import (
        Application,
        CommandHandler,
        ContextTypes,
    )
except ImportError:
    Update = None
    Bot = None
    Application = None
    CommandHandler = None
    ContextTypes = None

from ..core.signal import Signal
from ..core.formatter import format_for_telegram

logger = logging.getLogger(__name__)


class TelegramBot:
    """
    Telegram bot for Eve signal delivery.

    Usage:
        bot = TelegramBot(
            token="your_token",
            chat_id=-1001234567890  # negative for groups/channels
        )
        await bot.start()

    The bot posts signals to the configured chat and responds
    to commands for subscriber management.
    """

    def __init__(
        self,
        token: Optional[str] = None,
        chat_id: Optional[int] = None,
    ):
        """
        Initialize Telegram bot.

        Args:
            token: Telegram bot token. Defaults to TELEGRAM_TOKEN env var.
            chat_id: Chat to post signals. Defaults to TELEGRAM_CHAT_ID env var.
        """
        if Application is None:
            raise ImportError(
                "python-telegram-bot is not installed. "
                "Run: pip install python-telegram-bot"
            )

        self.token = token or os.getenv("TELEGRAM_TOKEN")
        self.chat_id = chat_id or int(os.getenv("TELEGRAM_CHAT_ID", "0"))

        if not self.token:
            raise ValueError("Telegram token is required")

        # Build application
        self.app = Application.builder().token(self.token).build()
        self._setup_handlers()

    def _setup_handlers(self) -> None:
        """Set up command handlers."""

        async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
            """Handle /start command."""
            await update.message.reply_text(
                "Welcome to Eve Signals!\n\n"
                "This bot delivers betting signals to subscribers.\n\n"
                "Commands:\n"
                "/status - Check your subscription\n"
                "/subscribe - Get subscription link\n"
                "/help - Show help\n"
            )

        async def status(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
            """Handle /status command."""
            user_id = update.effective_user.id

            # TODO: Look up subscription status in database
            # For now, just acknowledge the command
            await update.message.reply_text(
                "Checking your subscription status...\n\n"
                "⚠️ Status checking is not yet implemented.\n"
                "If you're in this group, you have access."
            )

        async def subscribe(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
            """Handle /subscribe command."""
            # TODO: Generate personalized Stripe checkout link
            await update.message.reply_text(
                "🔗 Subscribe here: [link coming soon]\n\n"
                "After payment, you'll receive an invite link to the signals group."
            )

        async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
            """Handle /help command."""
            await update.message.reply_text(
                "Eve Signal Bot Commands\n\n"
                "/start - Get started\n"
                "/status - Check your subscription status\n"
                "/subscribe - Get the subscription link\n"
                "/help - Show this message\n\n"
                "About Signals\n"
                "Signals are posted in this channel.\n"
                "Each signal includes: pick, odds, confidence level, "
                "and optional reasoning.\n\n"
                "Questions? Contact the admin."
            )

        # Register handlers
        self.app.add_handler(CommandHandler("start", start))
        self.app.add_handler(CommandHandler("status", status))
        self.app.add_handler(CommandHandler("subscribe", subscribe))
        self.app.add_handler(CommandHandler("help", help_command))

    async def start(self) -> None:
        """Start the Telegram bot."""
        logger.info("Starting Telegram bot...")
        await self.app.initialize()
        await self.app.start()
        await self.app.updater.start_polling()
        logger.info("Telegram bot started")

    async def stop(self) -> None:
        """Gracefully shut down the bot."""
        logger.info("Shutting down Telegram bot...")
        await self.app.updater.stop()
        await self.app.stop()
        await self.app.shutdown()

    async def post_signal(self, signal: Signal) -> str:
        """
        Post a signal to the signals chat.

        Args:
            signal: The signal to post

        Returns:
            Message ID of the posted signal

        Raises:
            RuntimeError: If posting fails
        """
        formatted = format_for_telegram(signal)

        try:
            message = await self.app.bot.send_message(
                chat_id=self.chat_id,
                text=formatted,
                parse_mode="HTML"
            )
            logger.info(f"Posted signal {signal.id} to Telegram: {message.message_id}")
            return str(message.message_id)
        except Exception as e:
            logger.error(f"Failed to post signal {signal.id}: {e}")
            raise RuntimeError(f"Failed to post signal: {e}")

    async def generate_invite_link(self) -> str:
        """
        Generate a one-time invite link for a new subscriber.

        Returns:
            Invite link URL

        Raises:
            RuntimeError: If link generation fails
        """
        # TODO: Implement
        # 1. Create chat invite link with member_limit=1
        # 2. Store link in database with subscriber association
        # 3. Return link
        raise NotImplementedError("Invite link generation not yet implemented")

    async def revoke_invite_link(self, link: str) -> bool:
        """
        Revoke an invite link.

        Args:
            link: The invite link to revoke

        Returns:
            True if successful
        """
        # TODO: Implement
        raise NotImplementedError("Invite link revocation not yet implemented")

    async def ban_user(self, user_id: int) -> bool:
        """
        Ban a user from the signals chat.

        Args:
            user_id: Telegram user ID

        Returns:
            True if successful
        """
        try:
            await self.app.bot.ban_chat_member(
                chat_id=self.chat_id,
                user_id=user_id
            )
            logger.info(f"Banned user {user_id} from Telegram chat")
            return True
        except Exception as e:
            logger.error(f"Failed to ban user {user_id}: {e}")
            return False


# Main entry point for running just the Telegram bot
async def main():
    """Run the Telegram bot standalone."""
    import asyncio

    logging.basicConfig(level=logging.INFO)

    bot = TelegramBot()
    try:
        await bot.start()
        # Keep running
        while True:
            await asyncio.sleep(1)
    except KeyboardInterrupt:
        await bot.stop()


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
