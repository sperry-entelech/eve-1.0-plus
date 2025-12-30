"""
Core signal processing and business logic.

This module handles:
- Signal creation and validation
- Signal formatting for different platforms
- Queue management
- Delivery tracking
"""

from .signal import Signal
from .queue import SignalQueue
from .formatter import Formatter

__all__ = ["Signal", "SignalQueue", "Formatter"]
