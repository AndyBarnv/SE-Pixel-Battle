import shutil
import sqlite3
from pathlib import Path

from flask import current_app, g


def get_db():
    if "db" not in g:
        path = Path(current_app.config["DATABASE"])
        path.parent.mkdir(parents=True, exist_ok=True)
        g.db = sqlite3.connect(path, timeout=10.0)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA busy_timeout = 5000")
        g.db.execute("PRAGMA journal_mode = WAL")
    return g.db


def close_db(exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def _columns(db, table):
    return {row["name"] for row in db.execute("PRAGMA table_info(" + table + ")")}


def _add_column(db, table, column, definition):
    if column not in _columns(db, table):
        db.execute("ALTER TABLE " + table + " ADD COLUMN " + column + " " + definition)


def init_db():
    db = get_db()
    db.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            yandex_id TEXT PRIMARY KEY,
            name TEXT,
            avatar TEXT,
            charges REAL DEFAULT 15,
            last_update TIMESTAMP,
            last_seen TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS pixels (
            x INTEGER,
            y INTEGER,
            color TEXT,
            author TEXT,
            author_id TEXT,
            PRIMARY KEY (x, y)
        );

        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            text TEXT,
            color TEXT,
            time_str TEXT
        );
        """
    )

    _add_column(db, "users", "charges", "REAL DEFAULT 15")
    _add_column(db, "users", "last_update", "TIMESTAMP")
    _add_column(db, "users", "last_seen", "TIMESTAMP")
    _add_column(db, "pixels", "author_id", "TEXT")

    db.execute("CREATE INDEX IF NOT EXISTS idx_pixels_author_id ON pixels (author_id)")
    db.execute("CREATE INDEX IF NOT EXISTS idx_users_last_seen ON users (last_seen)")

    # Backfill ownership for pixels created before author_id existed.
    db.execute(
        """
        UPDATE pixels
        SET author_id = (
            SELECT yandex_id FROM users
            WHERE users.name = pixels.author
            LIMIT 1
        )
        WHERE author_id IS NULL
        """
    )
    db.commit()


def bootstrap_legacy_database(app):
    if not app.config.get("BOOTSTRAP_LEGACY_DB", True):
        return

    target = Path(app.config["DATABASE"])
    default_target = Path(app.instance_path) / "place.db"
    legacy = Path(app.root_path) / "place.db"

    if target.resolve() != default_target.resolve():
        return
    if not target.exists() and legacy.exists():
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(legacy, target)


def init_app(app):
    app.teardown_appcontext(close_db)
    bootstrap_legacy_database(app)
    with app.app_context():
        init_db()
