"""
Admin interface routes.

Handles:
- Authentication (simple password for MVP)
- Signal CRUD
- Subscriber list
- Dashboard
"""

import logging
from functools import wraps
from datetime import datetime

try:
    from flask import (
        Blueprint,
        render_template,
        request,
        redirect,
        url_for,
        session,
        flash,
        current_app,
        jsonify,
    )
except ImportError:
    Blueprint = None

from ..core.signal import Signal, Confidence
from ..core.db import Database, SignalRepository

logger = logging.getLogger(__name__)

admin_bp = Blueprint("admin", __name__, url_prefix="/admin") if Blueprint else None


def login_required(f):
    """Decorator to require authentication."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("authenticated"):
            return redirect(url_for("admin.login"))
        return f(*args, **kwargs)
    return decorated


# ============== Authentication ==============

@admin_bp.route("/login", methods=["GET", "POST"])
def login():
    """Handle login."""
    if request.method == "POST":
        password = request.form.get("password")
        if password == current_app.config["ADMIN_PASSWORD"]:
            session["authenticated"] = True
            logger.info("Admin logged in")
            return redirect(url_for("admin.dashboard"))
        else:
            flash("Invalid password", "error")
            logger.warning("Failed login attempt")

    # TODO: Render actual login template
    return """
    <form method="post">
        <input type="password" name="password" placeholder="Password">
        <button type="submit">Login</button>
    </form>
    """


@admin_bp.route("/logout")
def logout():
    """Handle logout."""
    session.clear()
    return redirect(url_for("admin.login"))


# ============== Dashboard ==============

@admin_bp.route("/")
@login_required
def dashboard():
    """Main dashboard."""
    # TODO: Get actual stats from database
    stats = {
        "signals_today": 0,
        "signals_pending": 0,
        "active_subscribers": 0,
        "delivery_rate": "N/A",
    }

    # TODO: Render actual dashboard template
    return f"""
    <h1>Eve Admin</h1>
    <p>Signals today: {stats['signals_today']}</p>
    <p>Pending: {stats['signals_pending']}</p>
    <p>Active subscribers: {stats['active_subscribers']}</p>
    <p>Delivery rate: {stats['delivery_rate']}</p>
    <a href="/admin/signals">View Signals</a> |
    <a href="/admin/signals/new">New Signal</a> |
    <a href="/admin/subscribers">Subscribers</a> |
    <a href="/admin/logout">Logout</a>
    """


# ============== Signals ==============

@admin_bp.route("/signals")
@login_required
def list_signals():
    """List all signals."""
    # TODO: Paginate and filter
    # TODO: Get from database
    signals = []

    # TODO: Render actual template
    return f"""
    <h1>Signals</h1>
    <a href="/admin/signals/new">New Signal</a>
    <table>
        <tr>
            <th>Market</th>
            <th>Pick</th>
            <th>Odds</th>
            <th>Confidence</th>
            <th>Status</th>
            <th>Created</th>
        </tr>
        {''.join(f'<tr><td>{s.market}</td><td>{s.pick}</td><td>{s.odds}</td><td>{s.confidence}</td><td>{s.status}</td><td>{s.created_at}</td></tr>' for s in signals)}
    </table>
    """


@admin_bp.route("/signals/new", methods=["GET", "POST"])
@login_required
def new_signal():
    """Create a new signal."""
    if request.method == "POST":
        try:
            signal = Signal(
                market=request.form["market"],
                pick=request.form["pick"],
                odds=float(request.form["odds"]),
                confidence=Confidence(request.form["confidence"]),
                stake_suggestion=float(request.form["stake"]) if request.form.get("stake") else None,
                reasoning=request.form.get("reasoning") or None,
                expires_at=datetime.fromisoformat(request.form["expires"]) if request.form.get("expires") else None,
            )

            errors = signal.validate()
            if errors:
                for error in errors:
                    flash(error, "error")
                # Re-render form with data
            else:
                # TODO: Save to database
                # TODO: Add to queue
                flash("Signal created!", "success")
                logger.info(f"Signal created: {signal.id}")
                return redirect(url_for("admin.list_signals"))

        except ValueError as e:
            flash(f"Invalid input: {e}", "error")

    # TODO: Render actual form template
    return """
    <h1>New Signal</h1>
    <form method="post">
        <label>Market: <input type="text" name="market" required></label><br>
        <label>Pick: <input type="text" name="pick" required></label><br>
        <label>Odds (decimal): <input type="number" step="0.01" name="odds" required></label><br>
        <label>Confidence:
            <select name="confidence">
                <option value="high">High</option>
                <option value="medium">Medium</option>
                <option value="low">Low</option>
            </select>
        </label><br>
        <label>Stake (1-5 units): <input type="number" min="1" max="5" name="stake"></label><br>
        <label>Reasoning: <textarea name="reasoning"></textarea></label><br>
        <label>Expires: <input type="datetime-local" name="expires"></label><br>
        <button type="submit">Create Signal</button>
    </form>
    """


@admin_bp.route("/signals/<signal_id>")
@login_required
def view_signal(signal_id: str):
    """View signal details."""
    # TODO: Get signal from database
    # TODO: Show delivery history
    return f"Signal {signal_id} details"


# ============== Subscribers ==============

@admin_bp.route("/subscribers")
@login_required
def list_subscribers():
    """List all subscribers."""
    # TODO: Get from database
    # TODO: Filter by status
    # TODO: Render actual template
    return """
    <h1>Subscribers</h1>
    <p>Subscriber list will appear here.</p>
    """


# ============== API Endpoints ==============

@admin_bp.route("/api/signals", methods=["POST"])
@login_required
def api_create_signal():
    """
    API endpoint for creating signals.

    Useful for integrations or CLI tools.

    Request body:
        {
            "market": "NFL",
            "pick": "Chiefs -3.5",
            "odds": 1.91,
            "confidence": "high",
            "stake_suggestion": 2,
            "reasoning": "Optional reasoning"
        }

    Returns:
        201: {"id": "signal-uuid", "status": "pending"}
        400: {"error": "validation message"}
    """
    data = request.get_json()

    try:
        signal = Signal(
            market=data["market"],
            pick=data["pick"],
            odds=float(data["odds"]),
            confidence=Confidence(data["confidence"]),
            stake_suggestion=data.get("stake_suggestion"),
            reasoning=data.get("reasoning"),
        )

        errors = signal.validate()
        if errors:
            return jsonify({"errors": errors}), 400

        # TODO: Save to database
        # TODO: Add to queue

        return jsonify({
            "id": signal.id,
            "status": signal.status.value
        }), 201

    except (KeyError, ValueError) as e:
        return jsonify({"error": str(e)}), 400


@admin_bp.route("/api/stats")
@login_required
def api_stats():
    """
    API endpoint for dashboard stats.

    Returns:
        {
            "signals_today": 5,
            "signals_pending": 1,
            "active_subscribers": 42,
            "delivery_rate": 0.98
        }
    """
    # TODO: Get actual stats from database
    return jsonify({
        "signals_today": 0,
        "signals_pending": 0,
        "active_subscribers": 0,
        "delivery_rate": None
    })
