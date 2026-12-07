import math
from datetime import datetime, timedelta

from flask import current_app
from sqlalchemy import func, select
from sqlalchemy.orm import aliased

from models import Event, Pixel, User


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


def ensure_user(session, user):
    now = datetime.now().isoformat()
    user_row = session.get(User, user["id"])

    if user_row is None:
        user_row = User(
            yandex_id=user["id"],
            name=user["name"],
            avatar=user.get("avatar", ""),
            charges=_max_charges(),
            last_update=now,
            last_seen=now,
        )
        session.add(user_row)
    else:
        user_row.last_seen = now

    session.flush()
    return user_row


def calculate_charges(user_row):
    now = datetime.now()
    if user_row is None or not user_row.last_update:
        return _max_charges(), now

    try:
        last_update = datetime.fromisoformat(str(user_row.last_update))
    except (TypeError, ValueError):
        return _max_charges(), now

    stored = user_row.charges
    stored = _max_charges() if stored is None else float(stored)
    elapsed = max(0.0, (now - last_update).total_seconds())
    current = min(_max_charges(), stored + elapsed / _recharge_seconds())
    return current, now


def get_board_state(session, user=None):
    charges = _max_charges()
    if user:
        user_row = ensure_user(session, user)
        charges, _ = calculate_charges(user_row)

    pixels = session.scalars(select(Pixel)).all()

    other_pixel = aliased(Pixel)
    favorite_color = (
        select(other_pixel.color)
        .where(other_pixel.author_id == Pixel.author_id)
        .group_by(other_pixel.color)
        .order_by(func.count().desc())
        .limit(1)
        .correlate(Pixel)
        .scalar_subquery()
    )
    pixels_count = func.count().label("pixels_count")
    leaders_query = (
        select(
            Pixel.author.label("name"),
            User.avatar.label("avatar"),
            pixels_count,
            favorite_color.label("fav_color"),
        )
        .outerjoin(User, Pixel.author_id == User.yandex_id)
        .group_by(Pixel.author_id, Pixel.author, User.avatar)
        .order_by(pixels_count.desc())
        .limit(5)
    )
    leaders = [
        dict(row)
        for row in session.execute(leaders_query).mappings().all()
    ]

    events = session.scalars(
        select(Event).order_by(Event.id.desc()).limit(8)
    ).all()

    threshold = (datetime.now() - timedelta(seconds=15)).isoformat()
    online = session.scalar(
        select(func.count()).select_from(User).where(User.last_seen >= threshold)
    ) or 0

    session.commit()

    return {
        "pixels": {
            f"{pixel.x}_{pixel.y}": {
                "color": pixel.color,
                "author": pixel.author,
            }
            for pixel in pixels
        },
        "leaders": leaders,
        "events": [
            {
                "text": event.text,
                "color": event.color,
                "time_str": event.time_str,
            }
            for event in events
        ],
        "charges": round(charges, 2),
        "online": max(1, online),
    }


def apply_pixel(session, user, x, y, color):
    user_row = ensure_user(session, user)
    current_charges, now = calculate_charges(user_row)

    if current_charges < 1.0:
        wait_seconds = max(
            1, math.ceil((1.0 - current_charges) * _recharge_seconds())
        )
        raise PaintError(
            "Обойма пуста! Копим заряд...", status=429, retry_after=wait_seconds
        )

    pixel = session.get(Pixel, (x, y))
    old_author = pixel.author if pixel else None

    if pixel is None:
        pixel = Pixel(
            x=x,
            y=y,
            color=color,
            author=user["name"],
            author_id=user["id"],
        )
        session.add(pixel)
    else:
        pixel.color = color
        pixel.author = user["name"]
        pixel.author_id = user["id"]

    new_charges = current_charges - 1.0
    user_row.charges = new_charges
    user_row.last_update = now.isoformat()
    user_row.last_seen = now.isoformat()

    if old_author and old_author != user["name"]:
        event_text = f"{user['name']} отбил(а) клетку у {old_author} [{x},{y}]"
    else:
        event_text = f"{user['name']} закрасил(а) [{x},{y}]"

    session.add(
        Event(
            text=event_text,
            color=color,
            time_str=now.strftime("%H:%M:%S"),
        )
    )
    session.flush()

    return {
        "status": "ok",
        "author": user["name"],
        "charges": round(new_charges, 2),
    }
