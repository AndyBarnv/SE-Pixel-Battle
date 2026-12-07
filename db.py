import shutil
from contextlib import contextmanager
from pathlib import Path

from flask import current_app, g
from sqlalchemy import create_engine, event, inspect, select, text
from sqlalchemy.orm import Session
from sqlalchemy.pool import NullPool

from models import Base, Pixel, User


def _make_engine(path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    engine = create_engine(
        f"sqlite:///{path.as_posix()}",
        connect_args={"timeout": 10.0},
        poolclass=NullPool,
    )

    @event.listens_for(engine, "connect")
    def set_sqlite_pragma(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA busy_timeout = 5000")
        cursor.execute("PRAGMA journal_mode = WAL")
        cursor.close()

    return engine


def get_engine():
    return current_app.extensions["db_engine"]


def get_session():
    if "db_session" not in g:
        g.db_session = Session(bind=get_engine(), expire_on_commit=False)
    return g.db_session


def close_session(exception=None):
    session = g.pop("db_session", None)
    if session is not None:
        session.close()


@contextmanager
def immediate_transaction():
    # BEGIN IMMEDIATE prevents two users from reading and overwriting the same cell.
    engine = get_engine()
    with engine.connect() as connection:
        connection.exec_driver_sql("BEGIN IMMEDIATE")
        session = Session(bind=connection, expire_on_commit=False)
        try:
            yield session
            session.commit()
            connection.commit()
        except Exception:
            session.rollback()
            connection.rollback()
            raise
        finally:
            session.close()


def _migrate_schema(engine):
    inspector = inspect(engine)
    tables = set(inspector.get_table_names())
    statements = []

    if "users" in tables:
        columns = {column["name"] for column in inspector.get_columns("users")}
        if "charges" not in columns:
            statements.append("ALTER TABLE users ADD COLUMN charges REAL DEFAULT 15")
        if "last_update" not in columns:
            statements.append("ALTER TABLE users ADD COLUMN last_update TIMESTAMP")
        if "last_seen" not in columns:
            statements.append("ALTER TABLE users ADD COLUMN last_seen TIMESTAMP")

    if "pixels" in tables:
        columns = {column["name"] for column in inspector.get_columns("pixels")}
        if "author_id" not in columns:
            statements.append("ALTER TABLE pixels ADD COLUMN author_id TEXT")

    if statements:
        with engine.begin() as connection:
            for statement in statements:
                connection.execute(text(statement))


def _create_indexes(engine):
    for table in Base.metadata.tables.values():
        for index in table.indexes:
            index.create(bind=engine, checkfirst=True)


def _backfill_author_ids(engine):
    with Session(engine, expire_on_commit=False) as session:
        users = dict(session.execute(select(User.name, User.yandex_id)).all())
        pixels = session.scalars(
            select(Pixel).where(Pixel.author_id.is_(None))
        ).all()

        changed = False
        for pixel in pixels:
            author_id = users.get(pixel.author)
            if author_id is not None:
                pixel.author_id = author_id
                changed = True

        if changed:
            session.commit()


def init_db():
    engine = get_engine()
    Base.metadata.create_all(engine)
    _migrate_schema(engine)
    _create_indexes(engine)
    _backfill_author_ids(engine)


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
    bootstrap_legacy_database(app)
    app.extensions["db_engine"] = _make_engine(app.config["DATABASE"])
    app.teardown_appcontext(close_session)
    with app.app_context():
        init_db()
