"""Web arayüzü (HTML sayfaları)."""
from datetime import date

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from . import services as s

bp = Blueprint("web", __name__)

AYLAR = ("Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara")


@bp.app_template_filter("tarih_bilgi")
def tarih_bilgi(iso):
    """Teslim tarihini gün, ay, yıl ve kalan süre metnine çevirir."""
    t = date.fromisoformat(iso)
    fark = (t - date.today()).days
    if fark < 0:
        kalan = f"{-fark} gün gecikti"
    elif fark == 0:
        kalan = "Bugün teslim"
    elif fark == 1:
        kalan = "Yarın teslim"
    else:
        kalan = f"{fark} gün kaldı"
    return {"gun": t.day, "ay": AYLAR[t.month - 1], "yil": t.year, "kalan": kalan}


def _grupla(odevler):
    """Ödevleri aciliyete göre gruplar; boş gruplar gösterilmez."""
    gruplar = [
        ("gecikti", "Teslim tarihi geçti", [o for o in odevler if o["uyari"] == "gecikti"]),
        ("yaklasiyor", "3 gün içinde teslim", [o for o in odevler if o["uyari"] == "yaklasiyor"]),
        ("sonra", "Daha sonra",
         [o for o in odevler if not o["uyari"] and o["durum"] != "Teslim edildi"]),
        ("bitti", "Teslim edildi", [o for o in odevler if o["durum"] == "Teslim edildi"]),
    ]
    return [g for g in gruplar if g[2]]


def _odev_sayfasi(ogrenci=None):
    """Ödev listesi: ogrenci verilirse yalnızca o öğrencinin ödevleri."""
    filtre = {k: request.args.get(k) or None
              for k in ("ders", "durum", "oncelik", "arama", "ogrenci")}
    filtreli = any(filtre.values())
    if ogrenci:
        filtre["ogrenci"] = ogrenci["id"]
    return render_template(
        "index.html",
        ogrenci=ogrenci,
        ogrenciler=s.ogrencileri_listele(),
        gruplar=_grupla(s.odevleri_listele(**filtre)),
        ist=s.istatistikler(ogrenci["id"] if ogrenci else None),
        filtreli=filtreli,
        dersler=s.dersleri_listele(),
        durumlar=s.DURUMLAR,
        oncelikler=s.ONCELIKLER,
        filtre=filtre,
    )


@bp.get("/")
def index():
    return _odev_sayfasi()


@bp.get("/ogrenciler")
def ogrenciler():
    return render_template("ogrenciler.html", ogrenciler=s.ogrencileri_listele())


@bp.get("/ogrenci/<int:ogrenci_id>")
def ogrenci_detay(ogrenci_id):
    return _odev_sayfasi(s.ogrenci_getir(ogrenci_id) or abort(404))


@bp.route("/ogrenci/yeni", methods=["GET", "POST"])
def ogrenci_yeni():
    if request.method == "POST":
        try:
            o = s.ogrenci_ekle(request.form)
            flash(f"{o['ad']} eklendi. Şimdi ödevlerini ekleyebilirsin.", "basari")
            return redirect(url_for("web.ogrenci_detay", ogrenci_id=o["id"]))
        except s.DogrulamaHatasi as e:
            flash(str(e), "hata")
    return render_template("ogrenci_form.html", ogrenci=request.form, baslik="Yeni öğrenci")


@bp.route("/ogrenci/<int:ogrenci_id>/duzenle", methods=["GET", "POST"])
def ogrenci_duzenle(ogrenci_id):
    ogrenci = s.ogrenci_getir(ogrenci_id) or abort(404)
    if request.method == "POST":
        try:
            s.ogrenci_guncelle(ogrenci_id, request.form)
            flash("Öğrenci güncellendi.", "basari")
            return redirect(url_for("web.ogrenciler"))
        except s.DogrulamaHatasi as e:
            flash(str(e), "hata")
            ogrenci = request.form
    return render_template("ogrenci_form.html", ogrenci=ogrenci, baslik="Öğrenciyi düzenle")


@bp.post("/ogrenci/<int:ogrenci_id>/sil")
def ogrenci_sil(ogrenci_id):
    if s.ogrenci_sil(ogrenci_id):
        flash("Öğrenci ve ödevleri silindi.", "basari")
    return redirect(url_for("web.ogrenciler"))


@bp.route("/odev/yeni", methods=["GET", "POST"])
def yeni():
    ogrenciler = s.ogrencileri_listele()
    if not ogrenciler:
        flash("Ödev eklemek için önce bir öğrenci ekle.", "hata")
        return redirect(url_for("web.ogrenci_yeni"))
    if request.method == "POST":
        try:
            o = s.odev_ekle(request.form)
            flash("Ödev eklendi.", "basari")
            return redirect(url_for("web.ogrenci_detay", ogrenci_id=o["ogrenci_id"]))
        except s.DogrulamaHatasi as e:
            flash(str(e), "hata")
    return render_template(
        "form.html", odev=request.form or {"ogrenci_id": request.args.get("ogrenci")},
        baslik="Yeni ödev", ogrenciler=ogrenciler, dersler=s.dersleri_listele(),
        oncelikler=s.ONCELIKLER, durumlar=s.DURUMLAR,
    )


@bp.route("/odev/<int:odev_id>/duzenle", methods=["GET", "POST"])
def duzenle(odev_id):
    odev = s.odev_getir(odev_id)
    if odev is None:
        abort(404)
    if request.method == "POST":
        try:
            o = s.odev_guncelle(odev_id, request.form)
            flash("Ödev güncellendi.", "basari")
            return redirect(url_for("web.ogrenci_detay", ogrenci_id=o["ogrenci_id"]))
        except s.DogrulamaHatasi as e:
            flash(str(e), "hata")
            odev = request.form
    return render_template(
        "form.html", odev=odev, baslik="Ödevi düzenle", ogrenciler=s.ogrencileri_listele(), dersler=s.dersleri_listele(),
        oncelikler=s.ONCELIKLER, durumlar=s.DURUMLAR,
    )


@bp.post("/odev/<int:odev_id>/sil")
def sil(odev_id):
    if s.odev_sil(odev_id):
        flash("Ödev silindi.", "basari")
    return redirect(request.referrer or url_for("web.index"))


@bp.post("/odev/<int:odev_id>/durum")
def durum(odev_id):
    try:
        if s.durum_guncelle(odev_id, request.form.get("durum")) is None:
            abort(404)
    except s.DogrulamaHatasi as e:
        flash(str(e), "hata")
    return redirect(request.referrer or url_for("web.index"))


@bp.get("/istatistik")
def istatistik():
    return render_template("istatistik.html", ist=s.istatistikler(),
                           ogrenciler=s.ogrencileri_listele())
