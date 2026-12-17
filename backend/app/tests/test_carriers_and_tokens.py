from datetime import timedelta

import pytest
from pydantic import ValidationError

from app.core.config import Settings
from app.core.security import create_access_token
from app.strategies import keydelivery

NUMBER = "1Z999AA10123456784"


@pytest.fixture
def detected(monkeypatch):
    """Fake KeyDelivery detection. Fill the list to choose what it returns."""
    result = []
    monkeypatch.setattr(keydelivery, "detect_carrier", lambda _: result)
    return result


def add(client, **extra):
    return client.post("/api/packages/", json={"tracking_number": NUMBER, **extra})


def test_add_without_carrier_uses_detection(authenticated_client, detected):
    detected.extend([{"carrier_id": "not_supported"}, {"carrier_id": "ups"}])
    response = add(authenticated_client)
    assert response.status_code == 201
    assert response.json()["carrier"] == "ups"


def test_add_without_carrier_when_detection_fails(authenticated_client, detected):
    response = add(authenticated_client)
    assert response.status_code == 201
    assert response.json()["carrier"] == "auto"


def test_detect_endpoint(authenticated_client, detected):
    detected.append({"carrier_id": "gls"})
    response = authenticated_client.post("/api/packages/detect", json={"tracking_number": NUMBER})
    assert response.json() == {"carriers": [{"carrier_id": "gls", "carrier_name": "GLS"}]}


def test_change_carrier(authenticated_client, detected):
    package_id = add(authenticated_client, carrier="ups").json()["id"]
    url = f"/api/packages/{package_id}"
    assert authenticated_client.put(url, json={"carrier": "seur"}).json()["carrier"] == "seur"
    assert authenticated_client.put(url, json={"carrier": "nope"}).status_code == 400
    assert authenticated_client.get(url).json()["carrier"] == "seur"


def test_reset_token_is_not_an_access_token(client, test_user):
    token = create_access_token(
        {"sub": test_user.username, "type": "password_reset"}, timedelta(minutes=30)
    )
    response = client.get("/api/packages/", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 401


@pytest.mark.parametrize("key", ["", "your-secret-key-here-change-in-production"])
def test_placeholder_secret_key_is_rejected(key):
    with pytest.raises(ValidationError):
        Settings(SECRET_KEY=key, _env_file=None)
