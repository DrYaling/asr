from __future__ import annotations

import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from threading import RLock
from typing import Dict, Iterable, List, MutableMapping, Optional
from uuid import uuid4


def _utc_now() -> str:
    """Return an ISO-8601 timestamp in UTC with second precision."""
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class PlayerNotFound(Exception):
    """Raised when a player identifier cannot be resolved."""

    def __init__(self, player_id: str) -> None:
        super().__init__(f"Player with id {player_id} was not found")
        self.player_id = player_id


class DuplicatePlayerName(Exception):
    """Raised when the same player name is re-used."""

    def __init__(self, name: str) -> None:
        super().__init__(f"Player named {name} already exists")
        self.name = name


DEFAULT_PLAYERS: List[MutableMapping[str, object]] = [
    {
        "id": "d2b8d035-f1c5-4f29-8cc1-764820bafe96",
        "name": "Aria Sunstrider",
        "level": 32,
        "profession": "Ranger",
        "region": "NA",
        "gear_score": 1280,
        "is_active": True,
        "created_at": "2024-10-10T12:00:00+00:00",
        "updated_at": "2024-10-10T12:00:00+00:00",
    },
    {
        "id": "4e37c6d7-3b49-4a05-9ce9-90a0207ab03c",
        "name": "Braum Ironfist",
        "level": 28,
        "profession": "Guardian",
        "region": "EU",
        "gear_score": 1190,
        "is_active": True,
        "created_at": "2024-10-11T08:45:00+00:00",
        "updated_at": "2024-10-11T08:45:00+00:00",
    },
    {
        "id": "f15d984a-40a9-4bc9-9d3f-718fdc63cbe7",
        "name": "Mira Starling",
        "level": 24,
        "profession": "Arcanist",
        "region": "APAC",
        "gear_score": 980,
        "is_active": False,
        "created_at": "2024-10-12T06:20:00+00:00",
        "updated_at": "2024-10-15T19:30:00+00:00",
    },
]


class PlayerStore:
    """Simple JSON file backed player repository."""

    def __init__(self, data_path: str | Path, seed_data: Iterable[MutableMapping[str, object]] | None = None) -> None:
        self._data_path = Path(data_path)
        self._data_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = RLock()
        self._players: Dict[str, MutableMapping[str, object]] = {}
        self._seed_data = list(seed_data) if seed_data is not None else DEFAULT_PLAYERS
        self._load()

    # --------------------------------------------------------------------- #
    # Public API
    # --------------------------------------------------------------------- #
    def list_players(
        self,
        *,
        region: Optional[str] = None,
        is_active: Optional[bool] = None,
        search: Optional[str] = None,
    ) -> List[MutableMapping[str, object]]:
        with self._lock:
            players = [player.copy() for player in self._players.values()]

        if region:
            region_key = region.casefold()
            players = [p for p in players if isinstance(p.get("region"), str) and p["region"].casefold() == region_key]

        if is_active is not None:
            players = [p for p in players if p.get("is_active") is is_active]

        if search:
            key = search.casefold()
            players = [p for p in players if key in str(p.get("name", "")).casefold()]

        players.sort(
            key=lambda player: (
                not bool(player.get("is_active", True)),
                -int(player.get("level", 0)),
                -int(player.get("gear_score", 0)),
                player.get("name", ""),
            )
        )
        return players

    def get_player(self, player_id: str) -> MutableMapping[str, object]:
        with self._lock:
            player = self._players.get(player_id)
            if not player:
                raise PlayerNotFound(player_id)
            return player.copy()

    def create_player(self, payload: MutableMapping[str, object]) -> MutableMapping[str, object]:
        with self._lock:
            self._ensure_unique_name(payload["name"])
            now = _utc_now()
            player = {
                "id": str(uuid4()),
                "name": payload["name"],
                "level": payload["level"],
                "profession": payload["profession"],
                "region": payload.get("region", "Global"),
                "gear_score": payload.get("gear_score", 0),
                "is_active": bool(payload.get("is_active", True)),
                "created_at": now,
                "updated_at": now,
            }
            self._players[player["id"]] = player
            self._persist()
            return player.copy()

    def update_player(self, player_id: str, payload: MutableMapping[str, object]) -> MutableMapping[str, object]:
        with self._lock:
            player = self._players.get(player_id)
            if not player:
                raise PlayerNotFound(player_id)

            if "name" in payload:
                self._ensure_unique_name(payload["name"], ignore_player_id=player_id)

            player.update(payload)
            player["updated_at"] = _utc_now()
            self._persist()
            return player.copy()

    def deactivate_player(self, player_id: str) -> MutableMapping[str, object]:
        with self._lock:
            player = self._players.get(player_id)
            if not player:
                raise PlayerNotFound(player_id)
            player["is_active"] = False
            player["updated_at"] = _utc_now()
            self._persist()
            return player.copy()

    def summary(self) -> Dict[str, object]:
        with self._lock:
            players = list(self._players.values())

        total = len(players)
        active = sum(1 for player in players if player.get("is_active"))
        avg_level = round(sum(int(p.get("level", 0)) for p in players) / total, 2) if total else 0.0
        top_players = sorted(players, key=lambda p: (int(p.get("level", 0)), int(p.get("gear_score", 0))), reverse=True)[:3]
        regions = Counter(player.get("region", "Unknown") for player in players)

        return {
            "total": total,
            "active": active,
            "inactive": total - active,
            "average_level": avg_level,
            "regions": dict(regions),
            "top_players": [{"id": p["id"], "name": p["name"], "level": p["level"]} for p in top_players],
        }

    # --------------------------------------------------------------------- #
    # Internal helpers
    # --------------------------------------------------------------------- #
    def _load(self) -> None:
        if not self._data_path.exists():
            self._players = {player["id"]: dict(player) for player in self._seed_data}
            self._persist()
            return

        try:
            raw = json.loads(self._data_path.read_text(encoding="utf-8") or "[]")
        except (json.JSONDecodeError, OSError):
            self._players = {}
            return

        if isinstance(raw, list):
            self._players = {player["id"]: player for player in raw if isinstance(player, dict) and "id" in player}
        elif isinstance(raw, dict):
            self._players = raw  # Backwards compatibility
        else:
            self._players = {}

    def _persist(self) -> None:
        data = sorted(self._players.values(), key=lambda player: player.get("created_at", ""))
        self._data_path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

    def _ensure_unique_name(self, name: str, *, ignore_player_id: Optional[str] = None) -> None:
        key = name.casefold()
        for player_id, player in self._players.items():
            if player_id == ignore_player_id:
                continue
            current_name = str(player.get("name", "")).casefold()
            if current_name == key:
                raise DuplicatePlayerName(name)
