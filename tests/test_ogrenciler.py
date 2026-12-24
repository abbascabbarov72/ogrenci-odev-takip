import sqlite3

from app import create_app


def test_ogrenci_ekleme_ve_dogrulama(client):
    r = client.post("/api/ogrenciler", json={"ad": "Ayşe Örnek", "no": "2001"})
    assert r.status_code == 201
    assert r.get_json()["ad"] == "Ayşe Örnek"

    # Aynı numara, boş ad ve harfli numara reddedilir.
    for hatali in ({"ad": "Başka", "no": "2001"}, {"ad": " ", "no": "2002"}, {"ad": "X", "no": "abc"}):
        assert client.post("/api/ogrenciler", json=hatali).status_code == 400
    assert len(client.get("/api/ogrenciler").get_json()) == 1


def test_odev_ogrencisiz_eklenemez(client, ornek_odev):
    for deger in (None, 999, "abc"):
        r = client.post("/api/odevler", json={**ornek_odev, "ogrenci_id": deger})
        assert r.status_code == 400
        assert "öğrenci" in r.get_json()["hata"]


def test_her_ogrenci_kendi_odevlerini_gorur(client, ornek_odev):
    diger = client.post("/api/ogrenciler", json={"ad": "Mehmet Örnek", "no": "2003"}).get_json()
    client.post("/api/odevler", json=ornek_odev)
    client.post("/api/odevler", json={**ornek_odev, "baslik": "Graf ödevi", "ogrenci_id": diger["id"],
                                      "durum": "Teslim edildi"})

    liste = client.get(f"/api/odevler?ogrenci={diger['id']}").get_json()
    assert [o["baslik"] for o in liste] == ["Graf ödevi"]

    sayfa = client.get(f"/ogrenci/{diger['id']}").get_data(as_text=True)
    assert "Graf ödevi" in sayfa and "Docker raporu" not in sayfa

    ozet = {o["ad"]: o["yuzde"] for o in client.get("/api/istatistik").get_json()["ogrenciler"]}
    assert ozet == {"Deneme Öğrenci": 0, "Mehmet Örnek": 100}


def test_ogrenci_silinince_odevleri_de_silinir(client, ogrenci, ornek_odev):
    client.post("/api/odevler", json=ornek_odev)
    assert client.delete(f"/api/ogrenciler/{ogrenci['id']}").status_code == 204
    assert client.get("/api/odevler").get_json() == []
    assert client.get(f"/ogrenci/{ogrenci['id']}").status_code == 404


def test_ogrenci_web_formlari(client):
    # Öğrenci yokken ödev formu öğrenci eklemeye yönlendirir.
    assert client.get("/odev/yeni").headers["Location"].endswith("/ogrenci/yeni")
    r = client.post("/ogrenci/yeni", data={"ad": "Ayşe Örnek", "no": "2001"})
    assert r.status_code == 302
    client.post("/ogrenci/1/duzenle", data={"ad": "Ayşe Yılmaz", "no": "2001"})
    assert "Ayşe Yılmaz" in client.get("/ogrenciler").get_data(as_text=True)
    client.post("/ogrenci/1/sil")
    assert "Henüz öğrenci yok" in client.get("/ogrenciler").get_data(as_text=True)


def test_ogrenciler_turkce_siralanir(client):
    for no, ad in enumerate(["Zeynep", "mehmet", "Çağla", "Cem", "İpek", "Işıl"], start=1):
        client.post("/api/ogrenciler", json={"ad": ad, "no": str(no)})
    adlar = [o["ad"] for o in client.get("/api/ogrenciler").get_json()]
    assert adlar == ["Cem", "Çağla", "Işıl", "İpek", "mehmet", "Zeynep"]


def test_eski_veritabani_yukseltilir(tmp_path):
    yol = str(tmp_path / "eski.sqlite")
    db = sqlite3.connect(yol)
    db.executescript("""
        CREATE TABLE ders (id INTEGER PRIMARY KEY, ad TEXT NOT NULL UNIQUE);
        CREATE TABLE odev (id INTEGER PRIMARY KEY, ders_id INTEGER, baslik TEXT, aciklama TEXT,
                           teslim_tarihi TEXT, oncelik TEXT, durum TEXT, olusturma TEXT);
        INSERT INTO ders VALUES (1, 'Bulut');
        INSERT INTO odev VALUES (1, 1, 'Eski ödev', '', '2030-01-01', 'Orta', 'Yapılacak', '');
    """)
    db.close()
    client = create_app({"TESTING": True, "DATABASE": yol}).test_client()
    sayfa = client.get("/").get_data(as_text=True)
    assert "Eski ödev" in sayfa and "Öğrenci atanmadı" in sayfa
