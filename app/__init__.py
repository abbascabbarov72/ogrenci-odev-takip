"""Öğrenci Ödev Takip Sistemi - Flask uygulama fabrikası."""
import logging
import os
import time

from flask import Flask, g, request

from . import db


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev"),
        DATABASE=os.environ.get(
            "DATABASE_PATH", os.path.join(app.instance_path, "odevler.sqlite")
        ),
    )
    if test_config:
        app.config.update(test_config)

    os.makedirs(os.path.dirname(app.config["DATABASE"]) or ".", exist_ok=True)

    _setup_logging(app)
    db.init_app(app)

    from .routes import bp as web_bp
    from .api import bp as api_bp

    app.register_blueprint(web_bp)
    app.register_blueprint(api_bp)

    @app.before_request
    def _start_timer():
        g.start_time = time.perf_counter()

    @app.after_request
    def _log_request(response):
        sure_ms = (time.perf_counter() - g.get("start_time", time.perf_counter())) * 1000
        app.logger.info(
            "%s %s -> %s (%.1f ms)",
            request.method, request.path, response.status_code, sure_ms,
        )
        return response

    @app.get("/health")
    def health():
        try:
            db.get_db().execute("SELECT 1")
            return {"status": "ok", "database": "ok"}, 200
        except Exception as exc:  # pragma: no cover
            app.logger.error("Health check hatası: %s", exc)
            return {"status": "error", "database": "error"}, 503

    return app


def _setup_logging(app):
    handler = logging.StreamHandler()
    handler.setFormatter(
        logging.Formatter("%(asctime)s %(levelname)s [%(name)s] %(message)s")
    )
    app.logger.handlers = [handler]
    app.logger.setLevel(os.environ.get("LOG_LEVEL", "INFO"))
