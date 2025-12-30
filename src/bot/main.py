"""
Main entry point for running the Eve bot system.

Runs both Discord and Telegram bots together, along with
the signal queue processor.
"""

import asyncio
import logging
import signal
import sys

from ..core.queue import SignalQueue, QueueConfig
from ..core.db import Database
from .discord_bot import DiscordBot
from .telegram_bot import TelegramBot

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


class Eve:
    """
    Main Eve application.

    Coordinates the signal queue and delivery bots.
    """

    def __init__(self):
        self.db = Database()
        self.queue = SignalQueue(QueueConfig(), self.db)
        self.discord_bot = None
        self.telegram_bot = None
        self._shutdown_event = asyncio.Event()

    async def start(self) -> None:
        """Start all Eve components."""
        logger.info("Starting Eve...")

        # Initialize database
        self.db.init()

        # Initialize bots
        try:
            self.discord_bot = DiscordBot()
            logger.info("Discord bot initialized")
        except Exception as e:
            logger.warning(f"Discord bot disabled: {e}")

        try:
            self.telegram_bot = TelegramBot()
            logger.info("Telegram bot initialized")
        except Exception as e:
            logger.warning(f"Telegram bot disabled: {e}")

        if not self.discord_bot and not self.telegram_bot:
            logger.error("No bots configured. At least one is required.")
            sys.exit(1)

        # Register delivery handlers
        if self.discord_bot:
            self.queue.register_handler("discord", self.discord_bot.post_signal)
        if self.telegram_bot:
            self.queue.register_handler("telegram", self.telegram_bot.post_signal)

        # Start all components concurrently
        tasks = [self.queue.start()]

        if self.discord_bot:
            tasks.append(self.discord_bot.start())
        if self.telegram_bot:
            tasks.append(self.telegram_bot.start())

        # Wait for shutdown signal
        tasks.append(self._wait_for_shutdown())

        try:
            await asyncio.gather(*tasks)
        except asyncio.CancelledError:
            pass

    async def stop(self) -> None:
        """Stop all Eve components."""
        logger.info("Stopping Eve...")

        self.queue.stop()

        if self.discord_bot:
            await self.discord_bot.close()
        if self.telegram_bot:
            await self.telegram_bot.stop()

        logger.info("Eve stopped")

    async def _wait_for_shutdown(self) -> None:
        """Wait for shutdown signal."""
        await self._shutdown_event.wait()

    def request_shutdown(self) -> None:
        """Request graceful shutdown."""
        self._shutdown_event.set()


def setup_signal_handlers(eve: Eve, loop: asyncio.AbstractEventLoop) -> None:
    """Set up OS signal handlers for graceful shutdown."""

    def handler(signum, frame):
        logger.info(f"Received signal {signum}, shutting down...")
        eve.request_shutdown()
        loop.call_soon_threadsafe(eve._shutdown_event.set)

    signal.signal(signal.SIGINT, handler)
    signal.signal(signal.SIGTERM, handler)


async def main() -> None:
    """Main entry point."""
    eve = Eve()
    loop = asyncio.get_event_loop()
    setup_signal_handlers(eve, loop)

    try:
        await eve.start()
    finally:
        await eve.stop()


if __name__ == "__main__":
    asyncio.run(main())
