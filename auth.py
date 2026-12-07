import hmac
import secrets
from urllib.parse import urlencode

import requests
from flask import (
    Blueprint,
    abort,
    current_app,
    redirect,
    request,
    session,
    url_for,
)

from db import get_session
from security import validate_csrf
from services import ensure_user

bp = Blueprint("auth", __name__)

AUTHORIZE_URL = "https://oauth.yandex.ru/authorize"
TOKEN_URL = "https://oauth.yandex.ru/token"
INFO_URL = "https://login.yandex.ru/info"
AVATAR_BASE = "https://avatars.yandex.net/get-yapic/"


def _oauth_configured():
    return bool(
        current_app.config["YANDEX_CLIENT_ID"]
        and current_app.config["YANDEX_CLIENT_SECRET"]
    )


@bp.get("/login")
def login():
    if not _oauth_configured():
        abort(503, description="Вход через Яндекс не настроен.")

    state = secrets.token_urlsafe(32)
    session["oauth_state"] = state

    query = urlencode(
        {
            "response_type": "code",
            "client_id": current_app.config["YANDEX_CLIENT_ID"],
            "redirect_uri": current_app.config["YANDEX_REDIRECT_URI"],
            "state": state,
        }
    )
    return redirect(f"{AUTHORIZE_URL}?{query}")


@bp.get("/callback")
def callback():
    expected_state = session.pop("oauth_state", None)
    received_state = request.args.get("state", "")
    if (
        not expected_state
        or not received_state
        or not hmac.compare_digest(expected_state, received_state)
    ):
        abort(400, description="Некорректная сессия авторизации. Попробуйте войти снова.")

    if request.args.get("error"):
        abort(400, description="Яндекс отклонил авторизацию.")

    code = request.args.get("code")
    if not code:
        abort(400, description="Яндекс не вернул код авторизации.")

    timeout = current_app.config["API_TIMEOUT_SECONDS"]
    try:
        token_response = requests.post(
            TOKEN_URL,
            data={
                "grant_type": "authorization_code",
                "code": code,
                "client_id": current_app.config["YANDEX_CLIENT_ID"],
                "client_secret": current_app.config["YANDEX_CLIENT_SECRET"],
                "redirect_uri": current_app.config["YANDEX_REDIRECT_URI"],
            },
            timeout=timeout,
        )
        token_response.raise_for_status()
        token_payload = token_response.json()
        access_token = (
            token_payload.get("access_token")
            if isinstance(token_payload, dict)
            else None
        )

        if not access_token:
            abort(502, description="Не удалось получить токен Яндекса.")

        info_response = requests.get(
            INFO_URL,
            params={"format": "json"},
            headers={"Authorization": f"OAuth {access_token}"},
            timeout=timeout,
        )
        info_response.raise_for_status()
        user_info = info_response.json()
    except (requests.RequestException, ValueError):
        current_app.logger.exception("Yandex OAuth request failed")
        abort(502, description="Яндекс временно недоступен. Попробуйте позже.")

    if not isinstance(user_info, dict):
        abort(502, description="Яндекс вернул некорректные данные пользователя.")

    yandex_id = str(user_info.get("id", ""))
    if not yandex_id:
        abort(502, description="Яндекс не вернул данные пользователя.")

    name = (
        user_info.get("real_name")
        or user_info.get("display_name")
        or "Студент"
    )
    avatar_id = user_info.get("default_avatar_id")
    avatar_url = f"{AVATAR_BASE}{avatar_id}/islands-middle" if avatar_id else ""

    session.clear()
    session.permanent = True
    session["user"] = {"id": yandex_id, "name": name, "avatar": avatar_url}

    db_session = get_session()
    ensure_user(db_session, session["user"])
    db_session.commit()

    return redirect(url_for("main.magic"))


@bp.post("/logout")
def logout():
    validate_csrf(form=True)
    session.clear()
    return redirect(url_for("main.index"))
