from datetime import datetime, timezone
from typing import Optional

from app.models.watchlist import Watchlist
from app.repositories.sqlite import get_connection


def _row_to_watchlist(row) -> Watchlist:
    return Watchlist(
        id=row["id"],
        name=row["name"],
        created_at=row["created_at"],
        updated_at=row["updated_at"],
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
