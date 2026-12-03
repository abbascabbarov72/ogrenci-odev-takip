"""İş kuralları: ödev ekleme, güncelleme, listeleme, uyarılar ve istatistikler.

Web arayüzü (routes.py) ve REST API (api.py) aynı fonksiyonları kullanır.
"""
from datetime import date, timedelta

from .db import get_db

ONCELIKLER = ("Düşük", "Orta", "Yüksek")
DURUMLAR = ("Yapılacak", "Devam ediyor", "Teslim edildi")
YAKLASAN_GUN = 3


class DogrulamaHatasi(ValueError):
    """Kullanıcı girdisi geçersiz olduğunda fırlatılır."""


def _dogrula(veri):
    baslik = (veri.get("baslik") or "").strip()
    ders = (veri.get("ders") or "").strip()
    teslim = (veri.get("teslim_tarihi") or "").strip()
    oncelik = veri.get("oncelik") or "Orta"
    durum = veri.get("durum") or "Yapılacak"

    hatalar = []
    if not baslik:
        hatalar.append("Başlık boş olamaz.")
    if not ders:
        hatalar.append("Ders adı boş olamaz.")
    try:
        date.fromisoformat(teslim)
    except ValueError:
        hatalar.append("Teslim tarihi YYYY-AA-GG biçiminde olmalı.")
    if oncelik not in ONCELIKLER:
        hatalar.append("Geçersiz öncelik.")
    if durum not in DURUMLAR:
        hatalar.append("Geçersiz durum.")
    if hatalar:
        raise DogrulamaHatasi(" ".join(hatalar))

    return {
        "baslik": baslik,
        "ders": ders,
        "aciklama": (veri.get("aciklama") or "").strip(),
        "teslim_tarihi": teslim,
        "oncelik": oncelik,
        "durum": durum,
    }


def _ders_id(ad):
    db = get_db()
    db.execute("INSERT OR IGNORE INTO ders (ad) VALUES (?)", (ad,))
    return db.execute("SELECT id FROM ders WHERE ad = ?", (ad,)).fetchone()["id"]


def _uyari(satir, bugun=None):
    """Teslim tarihine göre uyarı: 'gecikti', 'yaklasiyor' veya None."""
    if satir["durum"] == "Teslim edildi":
        return None
    bugun = bugun or date.today()
    teslim = date.fromisoformat(satir["teslim_tarihi"])
    if teslim < bugun:
        return "gecikti"
    if teslim <= bugun + timedelta(days=YAKLASAN_GUN):
        return "yaklasiyor"
    return None


def _sozluk(satir):
    d = dict(satir)
    d["uyari"] = _uyari(satir)
    return d


# --- F1: Ödev ekleme, düzenleme, silme -------------------------------------

def odev_ekle(veri):
    v = _dogrula(veri)
    db = get_db()
    cur = db.execute(
        "INSERT INTO odev (ders_id, baslik, aciklama, teslim_tarihi, oncelik, durum)"
        " VALUES (?, ?, ?, ?, ?, ?)",
        (_ders_id(v["ders"]), v["baslik"], v["aciklama"],
         v["teslim_tarihi"], v["oncelik"], v["durum"]),
    )
    db.commit()
    return odev_getir(cur.lastrowid)


def odev_guncelle(odev_id, veri):
    if odev_getir(odev_id) is None:
        return None
    v = _dogrula(veri)
    db = get_db()
    db.execute(
        "UPDATE odev SET ders_id=?, baslik=?, aciklama=?, teslim_tarihi=?,"
        " oncelik=?, durum=? WHERE id=?",
        (_ders_id(v["ders"]), v["baslik"], v["aciklama"],
         v["teslim_tarihi"], v["oncelik"], v["durum"], odev_id),
    )
    db.commit()
    return odev_getir(odev_id)


def odev_sil(odev_id):
    db = get_db()
    cur = db.execute("DELETE FROM odev WHERE id = ?", (odev_id,))
    db.commit()
    return cur.rowcount > 0


def odev_getir(odev_id):
    satir = get_db().execute(
        "SELECT o.*, d.ad AS ders FROM odev o JOIN ders d ON d.id = o.ders_id"
        " WHERE o.id = ?",
        (odev_id,),
    ).fetchone()
    return _sozluk(satir) if satir else None


# --- F2: Listeleme, filtreleme, arama --------------------------------------

def odevleri_listele(ders=None, durum=None, oncelik=None, arama=None):
    sorgu = (
        "SELECT o.*, d.ad AS ders FROM odev o JOIN ders d ON d.id = o.ders_id"
        " WHERE 1=1"
    )
    params = []
    if ders:
        sorgu += " AND d.ad = ?"
        params.append(ders)
    if durum:
        sorgu += " AND o.durum = ?"
        params.append(durum)
    if oncelik:
        sorgu += " AND o.oncelik = ?"
        params.append(oncelik)
    if arama:
        sorgu += " AND (o.baslik LIKE ? OR o.aciklama LIKE ?)"
        params += [f"%{arama}%", f"%{arama}%"]
    sorgu += " ORDER BY o.teslim_tarihi ASC, o.id ASC"
    return [_sozluk(s) for s in get_db().execute(sorgu, params).fetchall()]


def dersleri_listele():
    return [r["ad"] for r in get_db().execute("SELECT ad FROM ders ORDER BY ad")]


# --- F3: Durum takibi -------------------------------------------------------

def durum_guncelle(odev_id, yeni_durum):
    if yeni_durum not in DURUMLAR:
        raise DogrulamaHatasi("Geçersiz durum.")
    db = get_db()
    cur = db.execute("UPDATE odev SET durum = ? WHERE id = ?", (yeni_durum, odev_id))
    db.commit()
    return odev_getir(odev_id) if cur.rowcount else None


# --- F4: Teslim tarihi uyarıları --------------------------------------------

def uyarilar():
    tum = odevleri_listele()
    return {
        "gecikti": [o for o in tum if o["uyari"] == "gecikti"],
        "yaklasiyor": [o for o in tum if o["uyari"] == "yaklasiyor"],
    }


# --- F5: İstatistikler ------------------------------------------------------

def istatistikler():
    tum = odevleri_listele()
    dersler = {}
    for o in tum:
        d = dersler.setdefault(o["ders"], {"toplam": 0, "tamamlanan": 0})
        d["toplam"] += 1
        if o["durum"] == "Teslim edildi":
            d["tamamlanan"] += 1
    for d in dersler.values():
        d["yuzde"] = round(100 * d["tamamlanan"] / d["toplam"])

    return {
        "toplam": len(tum),
        "tamamlanan": sum(o["durum"] == "Teslim edildi" for o in tum),
        "devam_eden": sum(o["durum"] == "Devam ediyor" for o in tum),
        "yapilacak": sum(o["durum"] == "Yapılacak" for o in tum),
        "geciken": sum(o["uyari"] == "gecikti" for o in tum),
        "dersler": dersler,
    }
