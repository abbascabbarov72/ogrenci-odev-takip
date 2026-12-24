"""REST API (JSON)."""
from flask import Blueprint, jsonify, request

from . import services as s

bp = Blueprint("api", __name__, url_prefix="/api")


def _hata(mesaj, kod):
    return jsonify({"hata": mesaj}), kod


@bp.get("/odevler")
def listele():
    filtre = {k: request.args.get(k) or None for k in ("ders", "durum", "oncelik", "arama", "ogrenci")}
    return jsonify(s.odevleri_listele(**filtre))


@bp.post("/odevler")
def ekle():
    try:
        return jsonify(s.odev_ekle(request.get_json(silent=True) or {})), 201
    except s.DogrulamaHatasi as e:
        return _hata(str(e), 400)


@bp.get("/odevler/<int:odev_id>")
def getir(odev_id):
    odev = s.odev_getir(odev_id)
    return jsonify(odev) if odev else _hata("Ödev bulunamadı.", 404)


@bp.put("/odevler/<int:odev_id>")
def guncelle(odev_id):
    try:
        odev = s.odev_guncelle(odev_id, request.get_json(silent=True) or {})
    except s.DogrulamaHatasi as e:
        return _hata(str(e), 400)
    return jsonify(odev) if odev else _hata("Ödev bulunamadı.", 404)


@bp.patch("/odevler/<int:odev_id>/durum")
def durum(odev_id):
    try:
        odev = s.durum_guncelle(odev_id, (request.get_json(silent=True) or {}).get("durum"))
    except s.DogrulamaHatasi as e:
        return _hata(str(e), 400)
    return jsonify(odev) if odev else _hata("Ödev bulunamadı.", 404)


@bp.delete("/odevler/<int:odev_id>")
def sil(odev_id):
    return ("", 204) if s.odev_sil(odev_id) else _hata("Ödev bulunamadı.", 404)


@bp.get("/ogrenciler")
def ogrenciler():
    return jsonify(s.ogrencileri_listele())


@bp.post("/ogrenciler")
def ogrenci_ekle():
    try:
        return jsonify(s.ogrenci_ekle(request.get_json(silent=True) or {})), 201
    except s.DogrulamaHatasi as e:
        return _hata(str(e), 400)


@bp.put("/ogrenciler/<int:ogrenci_id>")
def ogrenci_guncelle(ogrenci_id):
    try:
        ogrenci = s.ogrenci_guncelle(ogrenci_id, request.get_json(silent=True) or {})
    except s.DogrulamaHatasi as e:
        return _hata(str(e), 400)
    return jsonify(ogrenci) if ogrenci else _hata("Öğrenci bulunamadı.", 404)


@bp.delete("/ogrenciler/<int:ogrenci_id>")
def ogrenci_sil(ogrenci_id):
    return ("", 204) if s.ogrenci_sil(ogrenci_id) else _hata("Öğrenci bulunamadı.", 404)


@bp.get("/uyarilar")
def uyarilar():
    return jsonify(s.uyarilar())


@bp.get("/istatistik")
def istatistik():
    return jsonify({**s.istatistikler(), "ogrenciler": s.ogrencileri_listele()})
