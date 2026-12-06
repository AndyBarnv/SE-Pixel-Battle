from flask import Blueprint, current_app, render_template, session

from security import login_required

bp = Blueprint("main", __name__)


@bp.get("/")
def index():
    return render_template("index.html", user=session.get("user"))


@bp.get("/magic")
@login_required
def magic():
    return render_template(
        "magic.html",
        user=session["user"],
        grid_size=current_app.config["GRID_SIZE"],
        max_charges=current_app.config["MAX_CHARGES"],
        recharge_sec=current_app.config["RECHARGE_SECONDS"],
    )
