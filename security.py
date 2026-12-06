import hmac
import secrets
from functools import wraps

from flask import abort, redirect, request, session, url_for


def generate_csrf_token():
    token = session.get("csrf_token")
    if not token:
        token = secrets.token_urlsafe(32)
        session["csrf_token"] = token
    return token


def validate_csrf(form=False):
    expected = session.get("csrf_token")
    supplied = request.form.get("csrf_token") if form else request.headers.get(
        "X-CSRF-Token"
    )
    if not expected or not supplied or not hmac.compare_digest(expected, supplied):
        abort(400, description="Недействительный CSRF-токен.")


def csrf_protected(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        validate_csrf()
        return view(*args, **kwargs)

    return wrapped


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user" not in session:
            if request.path.startswith("/api/"):
                abort(401, description="Не авторизован.")
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)

    return wrapped
