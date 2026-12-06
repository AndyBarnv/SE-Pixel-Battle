import os
from pathlib import Path

from flask import Flask, jsonify, render_template, request
from werkzeug.exceptions import HTTPException

from config import Config
from security import generate_csrf_token


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)

    if app.config["SECRET_KEY"].startswith("dev-only-"):
        app.logger.warning(
            "SECRET_KEY is not configured; using a temporary development key."
        )

    from db import init_app as init_db_app
    from db import init_db

    init_db_app(app)

    from auth import bp as auth_bp
    from board import bp as board_bp
    from main import bp as main_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(board_bp)

    app.jinja_env.globals["csrf_token"] = generate_csrf_token

    @app.after_request
    def security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        if response.mimetype == "text/html":
            response.headers["Cache-Control"] = "no-store"
        return response

    @app.errorhandler(HTTPException)
    def handle_http_error(error):
        fallback_messages = {
            404: "Страница не найдена.",
            405: "Метод не поддерживается.",
            500: "Внутренняя ошибка сервера.",
        }
        message = fallback_messages.get(error.code, error.description)

        if request.path.startswith("/api/"):
            return jsonify({"error": message}), error.code
        return render_template("error.html", code=error.code, message=message), error.code

    @app.cli.command("init-db")
    def init_db_command():
        init_db()
        print("Database initialized.")

    return app


if __name__ == "__main__":
    create_app().run(debug=os.getenv("FLASK_DEBUG", "0") == "1")
