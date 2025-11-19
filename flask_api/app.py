from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional

from flask import Flask, abort, jsonify, request

try:
    from .storage import DuplicatePlayerName, PlayerNotFound, PlayerStore
except ImportError:  # pragma: no cover
    from storage import DuplicatePlayerName, PlayerNotFound, PlayerStore


def create_app(test_config: Optional[Dict[str, Any]] = None) -> Flask:
    """Create and configure the Flask application."""
    app = Flask(__name__)

    default_data_path = Path(__file__).with_name("data").joinpath("players.json")
    app.config.from_mapping(
        DATA_PATH=str(default_data_path),
    )

    if test_config:
        app.config.update(test_config)

    store = PlayerStore(app.config["DATA_PATH"])

    # ------------------------------------------------------------------ #
    # Helper utilities
    # ------------------------------------------------------------------ #
    def _json_body() -> Dict[str, Any]:
        if not request.is_json:
            abort(400, description="Request body must be JSON")
        payload = request.get_json()
        if not isinstance(payload, dict):
            abort(400, description="JSON body must be an object")
        return payload

    def _sanitize_player_payload(payload: Dict[str, Any], *, partial: bool = False) -> Dict[str, Any]:
        allowed_keys = {"name", "level", "profession", "region", "gear_score", "is_active"}
        unexpected = set(payload.keys()) - allowed_keys
        if unexpected:
            abort(400, description=f"Unexpected fields: {', '.join(sorted(unexpected))}")

        required = {"name", "level", "profession"}
        if not partial:
            missing = required - payload.keys()
            if missing:
                abort(400, description=f"Missing required fields: {', '.join(sorted(missing))}")

        sanitized: Dict[str, Any] = {}

        if "name" in payload:
            name = payload["name"]
            if not isinstance(name, str) or not name.strip():
                abort(400, description="name must be a non-empty string")
            sanitized["name"] = name.strip()

        if "level" in payload:
            level = payload["level"]
            if not isinstance(level, int) or level <= 0:
                abort(400, description="level must be a positive integer")
            sanitized["level"] = level

        if "profession" in payload:
            profession = payload["profession"]
            if not isinstance(profession, str) or not profession.strip():
                abort(400, description="profession must be a non-empty string")
            sanitized["profession"] = profession.strip()

        if "region" in payload:
            region = payload["region"]
            if not isinstance(region, str) or not region.strip():
                abort(400, description="region must be a non-empty string")
            sanitized["region"] = region.strip()

        if "gear_score" in payload:
            gear_score = payload["gear_score"]
            if not isinstance(gear_score, int) or gear_score < 0:
                abort(400, description="gear_score must be a non-negative integer")
            sanitized["gear_score"] = gear_score

        if "is_active" in payload:
            is_active = payload["is_active"]
            if not isinstance(is_active, bool):
                abort(400, description="is_active must be a boolean")
            sanitized["is_active"] = is_active

        return sanitized

    def _parse_bool_arg(value: Optional[str]) -> Optional[bool]:
        if value is None:
            return None
        lowered = value.strip().lower()
        if lowered in {"1", "true", "t", "yes", "y", "on"}:
            return True
        if lowered in {"0", "false", "f", "no", "n", "off"}:
            return False
        abort(400, description=f"Unable to parse boolean value: {value}")

    def _now_iso() -> str:
        return datetime.now(timezone.utc).isoformat(timespec="seconds")

    # ------------------------------------------------------------------ #
    # Routes
    # ------------------------------------------------------------------ #
    @app.get("/health")
    def health() -> Any:
        summary = store.summary()
        return jsonify(
            {
                "status": "ok",
                "timestamp": _now_iso(),
                "players": summary["total"],
                "active_players": summary["active"],
            }
        )

    @app.get("/players")
    def list_players() -> Any:
        region = request.args.get("region")
        is_active = _parse_bool_arg(request.args.get("is_active"))
        search = request.args.get("search")
        players = store.list_players(region=region, is_active=is_active, search=search)
        return jsonify({"count": len(players), "results": players})

    @app.get("/players/<player_id>")
    def retrieve_player(player_id: str) -> Any:
        player = store.get_player(player_id)
        return jsonify(player)

    @app.post("/players")
    def create_player() -> Any:
        payload = _sanitize_player_payload(_json_body())
        player = store.create_player(payload)
        return jsonify(player), 201

    @app.patch("/players/<player_id>")
    def update_player(player_id: str) -> Any:
        payload = _sanitize_player_payload(_json_body(), partial=True)
        if not payload:
            abort(400, description="No fields supplied for update")
        player = store.update_player(player_id, payload)
        return jsonify(player)

    @app.delete("/players/<player_id>")
    def deactivate_player(player_id: str) -> Any:
        player = store.deactivate_player(player_id)
        return jsonify({"message": "Player deactivated", "player": player})

    @app.get("/stats/summary")
    def stats_summary() -> Any:
        return jsonify(store.summary())

    # ------------------------------------------------------------------ #
    # Error handlers
    # ------------------------------------------------------------------ #
    @app.errorhandler(PlayerNotFound)
    def handle_not_found(exc: PlayerNotFound):  # type: ignore[override]
        return jsonify({"error": str(exc)}), 404

    @app.errorhandler(DuplicatePlayerName)
    def handle_duplicate(exc: DuplicatePlayerName):  # type: ignore[override]
        return jsonify({"error": str(exc)}), 409

    @app.errorhandler(400)
    def handle_bad_request(exc):  # type: ignore[override]
        description = getattr(exc, "description", "Invalid request")
        return jsonify({"error": description}), 400

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
