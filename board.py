import re

from flask import (
    Blueprint,
    abort,
    current_app,
    jsonify,
    request,
    session,
)

from db import get_session, immediate_transaction
from security import csrf_protected, login_required
from services import PaintError, apply_pixel, get_board_state

bp = Blueprint("board", __name__, url_prefix="/api")

HEX_COLOR = re.compile(r"^#[0-9a-fA-F]{6}$")


@bp.after_request
def no_store(response):
    response.headers["Cache-Control"] = "no-store"
    return response


@bp.get("/board")
@login_required
def get_board():
    return jsonify(get_board_state(get_session(), session["user"]))


@bp.post("/paint")
@login_required
@csrf_protected
def paint():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        abort(400, description="Ожидается JSON-объект.")

    x = payload.get("x")
    y = payload.get("y")
    color = payload.get("color")
    grid_size = current_app.config["GRID_SIZE"]

    if (
        not isinstance(x, int)
        or isinstance(x, bool)
        or not isinstance(y, int)
        or isinstance(y, bool)
    ):
        abort(400, description="Координаты должны быть целыми числами.")

    if not (0 <= x < grid_size and 0 <= y < grid_size):
        abort(400, description="Выход за границы холста.")

    if not isinstance(color, str) or not HEX_COLOR.fullmatch(color):
        abort(400, description="Цвет должен быть в формате #RRGGBB.")

    try:
        with immediate_transaction() as db_session:
            result = apply_pixel(
                db_session, session["user"], x, y, color.lower()
            )
    except PaintError as error:
        response = jsonify({"error": error.message})
        response.status_code = error.status
        if error.retry_after is not None:
            response.headers["Retry-After"] = str(error.retry_after)
        return response

    return jsonify(result)
