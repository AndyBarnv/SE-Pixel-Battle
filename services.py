import math
from datetime import datetime, timedelta

from flask import current_app


class PaintError(Exception):
    def __init__(self, message, status=400, retry_after=None):
        super().__init__(message)
        self.message = message
        self.status = status
        self.retry_after = retry_after


def _max_charges():
    return float(current_app.config["MAX_CHARGES"])


def _recharge_seconds():
    return float(current_app.config["RECHARGE_SECONDS"])


def ensure_user(db, user):
    now = datetime.now().isoformat()
    db.execute(
        """
        INSERT OR IGNORE INTO users
            (yandex_id, name, avatar, charges, last_update, last_seen)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            user["id"],
            user["name"],
            user.get("avatar", ""),
            _max_charges(),
            now,
            now,
        ),
    )
    db.execute(
        "UPDATE users SET last_seen = ? WHERE yandex_id = ?", (now, user["id"])
    )
    return db.execute(
        "SELECT * FROM users WHERE yandex_id = ?", (user["id"],)
    ).fetchone()


def calculate_charges(user_row):
    now = datetime.now()
    if user_row is None or not user_row["last_update"]:
        return _max_charges(), now

    try:
        last_update = datetime.fromisoformat(user_row["last_update"])
    except (TypeError, ValueError):
        return _max_charges(), now

    stored = user_row["charges"]
    stored = _max_charges() if stored is None else float(stored)
    elapsed = max(0.0, (now - last_update).total_seconds())
    current = min(_max_charges(), stored + elapsed / _recharge_seconds())
    return current, now


def get_board_state(db, user=None):
    charges = _max_charges()
    if user:
        row = ensure_user(db, user)
        charges, _ = calculate_charges(row)

    rows = db.execute("SELECT x, y, color, author FROM pixels").fetchall()

    leaders = db.execute(
        """
        SELECT
            p.author AS name,
            u.avatar AS avatar,
            COUNT(*) AS pixels_count,
            (
                SELECT color
                FROM pixels p2
                WHERE p2.author_id = p.author_id
                GROUP BY color
                ORDER BY COUNT(*) DESC
                LIMIT 1
            ) AS fav_color
        FROM pixels p
        LEFT JOIN users u ON p.author_id = u.yandex_id
        GROUP BY p.author_id, p.author
        ORDER BY pixels_count DESC
        LIMIT 5
        """
    ).fetchall()

    events = db.execute(
        "SELECT text, color, time_str FROM events ORDER BY id DESC LIMIT 8"
    ).fetchall()

    threshold = (datetime.now() - timedelta(seconds=15)).isoformat()
    online_row = db.execute(
        "SELECT COUNT(*) AS cnt FROM users WHERE last_seen >= ?", (threshold,)
    ).fetchone()

    # Persist last_seen/registration updates made above.
    db.commit()

    return {
        "pixels": {
            f"{row['x']}_{row['y']}": {
                "color": row["color"],
                "author": row["author"],
            }
            for row in rows
        },
        "leaders": [dict(row) for row in leaders],
        "events": [dict(row) for row in events],
        "charges": round(charges, 2),
        "online": max(1, online_row["cnt"] if online_row else 1),
    }


def apply_pixel(db, user, x, y, color):
    row = ensure_user(db, user)
    current_charges, now = calculate_charges(row)

    if current_charges < 1.0:
        wait_seconds = max(
            1, math.ceil((1.0 - current_charges) * _recharge_seconds())
        )
        raise PaintError(
            "Обойма пуста! Копим заряд...", status=429, retry_after=wait_seconds
        )

    old_pixel = db.execute(
        "SELECT author FROM pixels WHERE x = ? AND y = ?", (x, y)
    ).fetchone()

    db.execute(
        """
        INSERT OR REPLACE INTO pixels (x, y, color, author, author_id)
        VALUES (?, ?, ?, ?, ?)
        """,
        (x, y, color, user["name"], user["id"]),
    )

    new_charges = current_charges - 1.0
    db.execute(
        """
        UPDATE users
        SET charges = ?, last_update = ?, last_seen = ?
        WHERE yandex_id = ?
        """,
        (
            new_charges,
            now.isoformat(),
            now.isoformat(),
            user["id"],
        ),
    )

    if old_pixel and old_pixel["author"] != user["name"]:
        event_text = f"{user['name']} отбил(а) клетку у {old_pixel['author']} [{x},{y}]"
    else:
        event_text = f"{user['name']} закрасил(а) [{x},{y}]"

    db.execute(
        "INSERT INTO events (text, color, time_str) VALUES (?, ?, ?)",
        (event_text, color, now.strftime("%H:%M:%S")),
    )

    return {"status": "ok", "author": user["name"], "charges": round(new_charges, 2)}
