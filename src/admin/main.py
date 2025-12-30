"""
Main entry point for running the admin interface.
"""

import os
import logging

from .app import create_app

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def main():
    """Run the admin interface."""
    app = create_app()

    host = os.getenv("ADMIN_HOST", "127.0.0.1")
    port = int(os.getenv("ADMIN_PORT", "8000"))
    debug = os.getenv("DEBUG", "false").lower() == "true"

    logger.info(f"Starting admin interface on {host}:{port}")

    # In production, use gunicorn or similar
    # This is just for development
    app.run(host=host, port=port, debug=debug)


if __name__ == "__main__":
    main()
