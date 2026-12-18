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

    metrikler = {"istek": 0, "hata_4xx": 0, "hata_5xx": 0, "toplam_ms": 0.0}
    baslangic = time.time()

    @app.after_request
    def _log_request(response):
        sure_ms = (time.perf_counter() - g.get("start_time", time.perf_counter())) * 1000
        metrikler["istek"] += 1
        metrikler["toplam_ms"] += sure_ms
        if 400 <= response.status_code < 500:
            metrikler["hata_4xx"] += 1
        elif response.status_code >= 500:
            metrikler["hata_5xx"] += 1
        seviye = logging.WARNING if response.status_code >= 400 else logging.INFO
        app.logger.log(
            seviye,
            "%s %s -> %s (%.1f ms)",
            request.method, request.path, response.status_code, sure_ms,
        )
        return response

    @app.get("/health")
    def health():
        try:
            db.get_db().execute("SELECT 1")
            return {
                "status": "ok",
                "database": "ok",
                "version": os.environ.get("RENDER_GIT_COMMIT", "local")[:7],
            }, 200
        except Exception as exc:  # pragma: no cover
            app.logger.error("Health check hatası: %s", exc)
            return {"status": "error", "database": "error"}, 503

    @app.get("/metrics")
    def metrics():
        istek = metrikler["istek"]
        odev_sayisi = db.get_db().execute("SELECT COUNT(*) FROM odev").fetchone()[0]
        return {
            "uptime_saniye": round(time.time() - baslangic),
            "istek_sayisi": istek,
            "hata_4xx": metrikler["hata_4xx"],
            "hata_5xx": metrikler["hata_5xx"],
            "ortalama_yanit_ms": round(metrikler["toplam_ms"] / istek, 1) if istek else 0,
            "odev_sayisi": odev_sayisi,
            "worker_pid": os.getpid(),
            "ortam": "render" if os.environ.get("RENDER") else "local",
        }

    app.logger.info("Uygulama başlatıldı (veritabanı: %s)", app.config["DATABASE"])
    return app


def _setup_logging(app):
    handler = logging.StreamHandler()
    handler.setFormatter(
        logging.Formatter("%(asctime)s %(levelname)s [%(name)s] %(message)s")
    )
    app.logger.handlers = [handler]
    app.logger.setLevel(os.environ.get("LOG_LEVEL", "INFO"))
