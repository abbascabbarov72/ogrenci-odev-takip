"""Web arayüzü (HTML sayfaları)."""
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from . import services as s

bp = Blueprint("web", __name__)


@bp.get("/")
def index():
    filtre = {k: request.args.get(k) or None for k in ("ders", "durum", "oncelik", "arama")}
    return render_template(
        "index.html",
        odevler=s.odevleri_listele(**filtre),
        uyarilar=s.uyarilar(),
        dersler=s.dersleri_listele(),
        durumlar=s.DURUMLAR,
        oncelikler=s.ONCELIKLER,
        filtre=filtre,
    )


@bp.route("/odev/yeni", methods=["GET", "POST"])
def yeni():
    if request.method == "POST":
        try:
            s.odev_ekle(request.form)
            flash("Ödev eklendi.", "basari")
            return redirect(url_for("web.index"))
        except s.DogrulamaHatasi as e:
            flash(str(e), "hata")
    return render_template(
        "form.html", odev=request.form, baslik="Yeni Ödev",
        oncelikler=s.ONCELIKLER, durumlar=s.DURUMLAR,
    )


@bp.route("/odev/<int:odev_id>/duzenle", methods=["GET", "POST"])
def duzenle(odev_id):
    odev = s.odev_getir(odev_id)
    if odev is None:
        abort(404)
    if request.method == "POST":
        try:
            s.odev_guncelle(odev_id, request.form)
            flash("Ödev güncellendi.", "basari")
            return redirect(url_for("web.index"))
        except s.DogrulamaHatasi as e:
            flash(str(e), "hata")
            odev = request.form
    return render_template(
        "form.html", odev=odev, baslik="Ödevi Düzenle",
        oncelikler=s.ONCELIKLER, durumlar=s.DURUMLAR,
    )


@bp.post("/odev/<int:odev_id>/sil")
def sil(odev_id):
    if s.odev_sil(odev_id):
        flash("Ödev silindi.", "basari")
    return redirect(url_for("web.index"))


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
    return render_template("istatistik.html", ist=s.istatistikler())
