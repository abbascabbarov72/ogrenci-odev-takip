"""SQLite veritabanı bağlantısı ve şema."""
import sqlite3

from flask import current_app, g

SCHEMA = """
CREATE TABLE IF NOT EXISTS ders (
    id   INTEGER PRIMARY KEY AUTOINCREMENT,
    ad   TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS odev (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    ders_id       INTEGER NOT NULL REFERENCES ders(id),
    baslik        TEXT NOT NULL,
    aciklama      TEXT NOT NULL DEFAULT '',
    teslim_tarihi TEXT NOT NULL,
    oncelik       TEXT NOT NULL DEFAULT 'Orta'
                  CHECK (oncelik IN ('Düşük', 'Orta', 'Yüksek')),
    durum         TEXT NOT NULL DEFAULT 'Yapılacak'
                  CHECK (durum IN ('Yapılacak', 'Devam ediyor', 'Teslim edildi')),
    olusturma     TEXT NOT NULL DEFAULT (datetime('now'))
);
"""


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(_exc=None):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


def init_db():
    get_db().executescript(SCHEMA)


def init_app(app):
    app.teardown_appcontext(close_db)
    with app.app_context():
        init_db()
