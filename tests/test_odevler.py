from datetime import date, timedelta


def test_health_endpoint(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.get_json()["status"] == "ok"


def test_odev_ekleme(client, ornek_odev):
    r = client.post("/api/odevler", json=ornek_odev)
    assert r.status_code == 201
    veri = r.get_json()
    assert veri["baslik"] == "Docker raporu"
    assert veri["durum"] == "Yapılacak"

    liste = client.get("/api/odevler").get_json()
    assert len(liste) == 1


def test_gecersiz_odev_reddedilir(client):
    r = client.post("/api/odevler", json={"baslik": "", "ders": "X", "teslim_tarihi": "yanlis"})
    assert r.status_code == 400
    assert "Başlık" in r.get_json()["hata"]


def test_durum_guncelleme(client, ornek_odev):
    odev_id = client.post("/api/odevler", json=ornek_odev).get_json()["id"]
    r = client.patch(f"/api/odevler/{odev_id}/durum", json={"durum": "Teslim edildi"})
    assert r.status_code == 200
    assert r.get_json()["durum"] == "Teslim edildi"

    r = client.patch(f"/api/odevler/{odev_id}/durum", json={"durum": "Bilinmiyor"})
    assert r.status_code == 400


def test_filtreleme_ve_arama(client, ornek_odev):
    client.post("/api/odevler", json=ornek_odev)
    client.post("/api/odevler", json={**ornek_odev, "baslik": "Kanban", "ders": "Proje Yönetimi",
                                      "oncelik": "Düşük"})

    assert len(client.get("/api/odevler?ders=Proje Yönetimi").get_json()) == 1
    assert len(client.get("/api/odevler?oncelik=Yüksek").get_json()) == 1
    assert client.get("/api/odevler?arama=Kanban").get_json()[0]["baslik"] == "Kanban"


def test_teslim_tarihi_uyarilari(client, ornek_odev):
    dun = (date.today() - timedelta(days=1)).isoformat()
    yarin = (date.today() + timedelta(days=1)).isoformat()
    client.post("/api/odevler", json={**ornek_odev, "teslim_tarihi": dun})
    client.post("/api/odevler", json={**ornek_odev, "teslim_tarihi": yarin})
    client.post("/api/odevler", json={**ornek_odev, "teslim_tarihi": dun, "durum": "Teslim edildi"})

    u = client.get("/api/uyarilar").get_json()
    assert len(u["gecikti"]) == 1
    assert len(u["yaklasiyor"]) == 1


def test_istatistik(client, ornek_odev):
    a = client.post("/api/odevler", json=ornek_odev).get_json()["id"]
    client.post("/api/odevler", json=ornek_odev)
    client.patch(f"/api/odevler/{a}/durum", json={"durum": "Teslim edildi"})

    ist = client.get("/api/istatistik").get_json()
    assert ist["toplam"] == 2
    assert ist["tamamlanan"] == 1
    assert ist["dersler"]["Bulut ve DevOps"]["yuzde"] == 50


def test_silme(client, ornek_odev):
    odev_id = client.post("/api/odevler", json=ornek_odev).get_json()["id"]
    assert client.delete(f"/api/odevler/{odev_id}").status_code == 204
    assert client.get(f"/api/odevler/{odev_id}").status_code == 404


def test_web_sayfalari_acilir(client, ornek_odev):
    client.post("/odev/yeni", data=ornek_odev)
    r = client.get("/")
    assert r.status_code == 200
    assert "Docker raporu" in r.get_data(as_text=True)
    assert client.get("/istatistik").status_code == 200
