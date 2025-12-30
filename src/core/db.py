"""
Database layer.

SQLite for MVP, designed to migrate to Postgres later.
Uses SQLAlchemy for ORM - schema stays the same either way.
"""

import os
from datetime import datetime
from typing import Optional
from contextlib import contextmanager
import logging

from sqlalchemy import (
    create_engine,
    Column,
    String,
    Float,
    DateTime,
    Integer,
    Text,
    Index,
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session

logger = logging.getLogger(__name__)

Base = declarative_base()


class SignalModel(Base):
    """SQLAlchemy model for signals."""

    __tablename__ = "signals"

    id = Column(String(36), primary_key=True)
    market = Column(String(100), nullable=False)
    pick = Column(String(500), nullable=False)
    odds = Column(Float, nullable=False)
    confidence = Column(String(10), nullable=False)
    stake_suggestion = Column(Float, nullable=True)
    reasoning = Column(Text, nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    expires_at = Column(DateTime, nullable=True)
    status = Column(String(20), nullable=False, default="pending")
    discord_message_id = Column(String(50), nullable=True)
    telegram_message_id = Column(String(50), nullable=True)
    delivered_at = Column(DateTime, nullable=True)
    retry_count = Column(Integer, default=0)
    created_by = Column(String(100), nullable=True)

    __table_args__ = (
        Index("idx_signals_status", "status"),
        Index("idx_signals_created", "created_at"),
    )


class SubscriberModel(Base):
    """SQLAlchemy model for subscribers."""

    __tablename__ = "subscribers"

    id = Column(String(36), primary_key=True)
    email = Column(String(255), unique=True, nullable=False)
    stripe_customer_id = Column(String(50), unique=True, nullable=True)
    stripe_subscription_id = Column(String(50), nullable=True)
    status = Column(String(20), nullable=False, default="trial")
    discord_user_id = Column(String(50), nullable=True)
    telegram_user_id = Column(String(50), nullable=True)
    subscribed_at = Column(DateTime, nullable=True)
    cancelled_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    __table_args__ = (
        Index("idx_subscribers_status", "status"),
        Index("idx_subscribers_stripe", "stripe_customer_id"),
    )


class DeliveryLogModel(Base):
    """SQLAlchemy model for delivery logs."""

    __tablename__ = "delivery_log"

    id = Column(Integer, primary_key=True, autoincrement=True)
    signal_id = Column(String(36), nullable=False)
    platform = Column(String(20), nullable=False)
    status = Column(String(20), nullable=False)
    error_message = Column(Text, nullable=True)
    attempted_at = Column(DateTime, nullable=False, default=datetime.utcnow)


class Database:
    """
    Database connection and operations.

    Usage:
        db = Database("sqlite:///eve.db")
        db.init()

        with db.session() as session:
            signal = session.query(SignalModel).first()
    """

    def __init__(self, url: Optional[str] = None):
        """
        Initialize database connection.

        Args:
            url: Database URL. Defaults to DATABASE_URL env var or sqlite:///eve.db
        """
        self.url = url or os.getenv("DATABASE_URL", "sqlite:///eve.db")
        self.engine = create_engine(self.url, echo=False)
        self._session_factory = sessionmaker(bind=self.engine)

    def init(self) -> None:
        """Create all tables."""
        Base.metadata.create_all(self.engine)
        logger.info(f"Database initialized at {self.url}")

    def drop_all(self) -> None:
        """Drop all tables. Use with caution."""
        Base.metadata.drop_all(self.engine)
        logger.warning("All tables dropped")

    @contextmanager
    def session(self):
        """
        Get a database session.

        Usage:
            with db.session() as session:
                session.add(some_object)
                session.commit()
        """
        session = self._session_factory()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()


# Repository pattern for cleaner data access

class SignalRepository:
    """Data access for signals."""

    def __init__(self, db: Database):
        self.db = db

    def create(self, signal) -> None:
        """Save a new signal."""
        # TODO: Convert Signal dataclass to SignalModel and save
        raise NotImplementedError()

    def get_by_id(self, signal_id: str):
        """Get signal by ID."""
        # TODO: Implement
        raise NotImplementedError()

    def get_pending(self, limit: int = 100) -> list:
        """Get pending signals, oldest first."""
        # TODO: Implement
        raise NotImplementedError()

    def update_status(self, signal_id: str, status: str) -> None:
        """Update signal status."""
        # TODO: Implement
        raise NotImplementedError()

    def get_recent(self, hours: int = 24) -> list:
        """Get signals from the last N hours."""
        # TODO: Implement
        raise NotImplementedError()


class SubscriberRepository:
    """Data access for subscribers."""

    def __init__(self, db: Database):
        self.db = db

    def create(self, subscriber) -> None:
        """Save a new subscriber."""
        # TODO: Implement
        raise NotImplementedError()

    def get_by_email(self, email: str):
        """Get subscriber by email."""
        # TODO: Implement
        raise NotImplementedError()

    def get_by_stripe_id(self, stripe_customer_id: str):
        """Get subscriber by Stripe customer ID."""
        # TODO: Implement
        raise NotImplementedError()

    def update_status(self, subscriber_id: str, status: str) -> None:
        """Update subscriber status."""
        # TODO: Implement
        raise NotImplementedError()

    def get_active(self) -> list:
        """Get all active subscribers."""
        # TODO: Implement
        raise NotImplementedError()

    def count_by_status(self) -> dict:
        """Get subscriber counts grouped by status."""
        # TODO: Implement
        raise NotImplementedError()


# CLI for database management
if __name__ == "__main__":
    import sys

    db = Database()

    if len(sys.argv) < 2:
        print("Usage: python -m src.core.db [init|check|drop]")
        sys.exit(1)

    command = sys.argv[1]

    if command == "init":
        db.init()
        print("Database initialized")
    elif command == "check":
        # Try to connect and query
        try:
            with db.session() as session:
                session.execute("SELECT 1")
            print("Database connection OK")
        except Exception as e:
            print(f"Database error: {e}")
            sys.exit(1)
    elif command == "drop":
        confirm = input("Are you sure? This will delete all data. (yes/no): ")
        if confirm.lower() == "yes":
            db.drop_all()
            print("All tables dropped")
        else:
            print("Aborted")
    else:
        print(f"Unknown command: {command}")
        sys.exit(1)
