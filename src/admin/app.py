"""
Flask application factory for admin interface.
"""

import os
import logging

# Flask imports - will fail until installed
try:
    from flask import Flask
except ImportError:
    Flask = None

logger = logging.getLogger(__name__)


def create_app(config: dict = None) -> "Flask":
    """
    Create and configure the Flask application.

    Args:
        config: Optional configuration overrides

    Returns:
        Configured Flask application
    """
    if Flask is None:
        raise ImportError("Flask is not installed. Run: pip install flask")

    app = Flask(__name__)

    # Default configuration
    app.config.update(
        SECRET_KEY=os.getenv("SECRET_KEY", os.urandom(24)),
        ADMIN_PASSWORD=os.getenv("ADMIN_PASSWORD", "changeme"),
        SESSION_COOKIE_SECURE=True,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
    )

    # Override with provided config
    if config:
        app.config.update(config)

    # Register blueprints
    from .routes import admin_bp
    from .webhooks import webhook_bp

    app.register_blueprint(admin_bp)
    app.register_blueprint(webhook_bp)

    # Set up error handlers
    @app.errorhandler(404)
    def not_found(e):
        return {"error": "Not found"}, 404

    @app.errorhandler(500)
    def server_error(e):
        logger.error(f"Server error: {e}")
        return {"error": "Internal server error"}, 500

    logger.info("Admin app created")
    return app
