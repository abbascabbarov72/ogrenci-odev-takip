import pytest

from app import create_app


@pytest.fixture
def app(tmp_path):
    return create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.sqlite")})


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def ogrenci(client):
    return client.post("/api/ogrenciler", json={"ad": "Deneme Öğrenci", "no": "1001"}).get_json()


@pytest.fixture
def ornek_odev(ogrenci):
    return {
        "ogrenci_id": ogrenci["id"],
        "baslik": "Docker raporu",
        "ders": "Bulut ve DevOps",
        "aciklama": "Dockerfile açıklaması",
        "teslim_tarihi": "2030-01-15",
        "oncelik": "Yüksek",
    }
