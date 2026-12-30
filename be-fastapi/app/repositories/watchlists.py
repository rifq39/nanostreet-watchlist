import sqlite3
from datetime import datetime, timezone
from typing import List, Optional

from app.models.asset import Asset, AssetType
from app.models.watchlist import Watchlist, WatchlistItem
from app.repositories.sqlite import get_connection


def _row_to_watchlist(row) -> Watchlist:
    return Watchlist(
        id=row["id"],
        name=row["name"],
        created_at=row["created_at"],
        updated_at=row["updated_at"],
    )


def _row_to_item(row) -> WatchlistItem:
    return WatchlistItem(
        id=row["id"],
        watchlist_id=row["watchlist_id"],
        asset_id=row["asset_id"],
        type=AssetType(row["asset_type"]),
        symbol=row["symbol"],
        name=row["name"],
        provider_id=row["provider_id"],
        position=row["position"],
        created_at=row["created_at"],
    )


class WatchlistRepository:
    def create(self, name: str) -> Watchlist:
        now = datetime.now(timezone.utc).isoformat()
        with get_connection() as connection:
            cursor = connection.execute(
                """
                INSERT INTO watchlists (name, created_at, updated_at)
                VALUES (?, ?, ?)
                """,
                (name, now, now),
            )
            connection.commit()
            row = connection.execute(
                "SELECT id, name, created_at, updated_at FROM watchlists WHERE id = ?",
                (cursor.lastrowid,),
            ).fetchone()
        return _row_to_watchlist(row)

    def list(self) -> list[Watchlist]:
        with get_connection() as connection:
            rows = connection.execute(
                """
                SELECT id, name, created_at, updated_at
                FROM watchlists
                ORDER BY id ASC
                """
            ).fetchall()
        return [_row_to_watchlist(row) for row in rows]

    def get(self, watchlist_id: int) -> Optional[Watchlist]:
        with get_connection() as connection:
            row = connection.execute(
                "SELECT id, name, created_at, updated_at FROM watchlists WHERE id = ?",
                (watchlist_id,),
            ).fetchone()
        return _row_to_watchlist(row) if row else None

    def update(self, watchlist_id: int, name: str) -> Optional[Watchlist]:
        now = datetime.now(timezone.utc).isoformat()
        with get_connection() as connection:
            cursor = connection.execute(
                """
                UPDATE watchlists
                SET name = ?, updated_at = ?
                WHERE id = ?
                """,
                (name, now, watchlist_id),
            )
            connection.commit()
            if cursor.rowcount == 0:
                return None
            row = connection.execute(
                "SELECT id, name, created_at, updated_at FROM watchlists WHERE id = ?",
                (watchlist_id,),
            ).fetchone()
        return _row_to_watchlist(row)

    def delete(self, watchlist_id: int) -> bool:
        with get_connection() as connection:
            cursor = connection.execute(
                "DELETE FROM watchlists WHERE id = ?",
                (watchlist_id,),
            )
            connection.commit()
            return cursor.rowcount > 0

    def list_items(self, watchlist_id: int) -> List[WatchlistItem]:
        with get_connection() as connection:
            rows = connection.execute(
                """
                SELECT id, watchlist_id, asset_id, asset_type, provider_id, symbol, name, position, created_at
                FROM watchlist_items
                WHERE watchlist_id = ?
                ORDER BY position ASC, id ASC
                """,
                (watchlist_id,),
            ).fetchall()
        return [_row_to_item(row) for row in rows]

    def get_item(self, watchlist_id: int, asset_id: str) -> Optional[WatchlistItem]:
        with get_connection() as connection:
            row = connection.execute(
                """
                SELECT id, watchlist_id, asset_id, asset_type, provider_id, symbol, name, position, created_at
                FROM watchlist_items
                WHERE watchlist_id = ? AND asset_id = ?
                """,
                (watchlist_id, asset_id),
            ).fetchone()
        return _row_to_item(row) if row else None

    def add_item(self, watchlist_id: int, asset: Asset) -> WatchlistItem:
        now = datetime.now(timezone.utc).isoformat()
        with get_connection() as connection:
            next_position = connection.execute(
                """
                SELECT COALESCE(MAX(position), -1) + 1 AS next_position
                FROM watchlist_items
                WHERE watchlist_id = ?
                """,
                (watchlist_id,),
            ).fetchone()["next_position"]
            try:
                cursor = connection.execute(
                    """
                    INSERT INTO watchlist_items (
                        watchlist_id, asset_id, asset_type, provider_id, symbol, name, position, created_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        watchlist_id,
                        asset.id,
                        asset.type.value,
                        asset.provider_id,
                        asset.symbol,
                        asset.name,
                        next_position,
                        now,
                    ),
                )
            except sqlite3.IntegrityError as exc:
                raise ValueError("duplicate") from exc
            connection.execute(
                "UPDATE watchlists SET updated_at = ? WHERE id = ?",
                (now, watchlist_id),
            )
            connection.commit()
            row = connection.execute(
                """
                SELECT id, watchlist_id, asset_id, asset_type, provider_id, symbol, name, position, created_at
                FROM watchlist_items
                WHERE id = ?
                """,
                (cursor.lastrowid,),
            ).fetchone()
        return _row_to_item(row)

    def delete_item(self, watchlist_id: int, asset_id: str) -> bool:
        now = datetime.now(timezone.utc).isoformat()
        with get_connection() as connection:
            cursor = connection.execute(
                """
                DELETE FROM watchlist_items
                WHERE watchlist_id = ? AND asset_id = ?
                """,
                (watchlist_id, asset_id),
            )
            if cursor.rowcount == 0:
                connection.commit()
                return False
            remaining = connection.execute(
                """
                SELECT id
                FROM watchlist_items
                WHERE watchlist_id = ?
                ORDER BY position ASC, id ASC
                """,
                (watchlist_id,),
            ).fetchall()
            for position, row in enumerate(remaining):
                connection.execute(
                    "UPDATE watchlist_items SET position = ? WHERE id = ?",
                    (position, row["id"]),
                )
            connection.execute(
                "UPDATE watchlists SET updated_at = ? WHERE id = ?",
                (now, watchlist_id),
            )
            connection.commit()
            return True
