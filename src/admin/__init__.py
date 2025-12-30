"""
Admin interface for signal management.

A simple web interface for:
- Creating and managing signals
- Viewing subscribers
- Basic analytics

Built with Flask for MVP simplicity.
"""

from .app import create_app
from .routes import admin_bp

__all__ = ["create_app", "admin_bp"]
