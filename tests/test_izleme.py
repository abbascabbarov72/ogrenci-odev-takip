def test_metrics_endpoint(client, ornek_odev):
    client.post("/api/odevler", json=ornek_odev)
    client.get("/olmayan-sayfa")

    veri = client.get("/metrics").get_json()
    assert veri["odev_sayisi"] == 1
    assert veri["istek_sayisi"] >= 2
    assert veri["hata_4xx"] >= 1
    assert veri["uptime_saniye"] >= 0
