from pathlib import Path

from app.constants import MIGRATIONS_DIR
from app.repositories.sqlite import get_connection, init_db


def expected_versions() -> list[str]:
    return [path.stem for path in sorted(MIGRATIONS_DIR.glob("*.sql"))]


def test_init_db_applies_watchlists_migration(tmp_path: Path):
    db_path = tmp_path / "nanostreet.db"
    init_db(str(db_path))

    assert db_path.exists()
    with get_connection(str(db_path)) as connection:
        tables = {
            row["name"]
            for row in connection.execute("SELECT name FROM sqlite_master WHERE type='table'")
        }
        versions = [
            row["version"]
            for row in connection.execute("SELECT version FROM schema_migrations ORDER BY version")
        ]
        columns = {
            row["name"]: row["type"]
            for row in connection.execute("PRAGMA table_info(watchlists)")
        }
    assert "watchlists" in tables
    assert versions == expected_versions()
    assert versions[0].startswith("2026")
    assert versions[0].endswith("_create_watchlists")
    assert columns["id"] == "INTEGER"
    assert columns["created_at"] == "DATETIME"
    assert columns["updated_at"] == "DATETIME"


def test_init_db_does_not_reapply_migrations(tmp_path: Path):
    db_path = tmp_path / "nanostreet.db"
    init_db(str(db_path))
    init_db(str(db_path))

    with get_connection(str(db_path)) as connection:
        count = connection.execute("SELECT COUNT(*) AS n FROM schema_migrations").fetchone()["n"]
    assert count == len(expected_versions())
