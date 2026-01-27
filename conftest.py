import pytest
import requests
import random
import string


def generate_random_string(length: int) -> str:
    letters = string.ascii_lowercase
    return ''.join(random.choice(letters) for _ in range(length))


@pytest.fixture
def courier_data():
    login = generate_random_string(10)
    password = generate_random_string(10)
    first_name = generate_random_string(10)

    payload = {
        "login": login,
        "password": password,
        "firstName": first_name
    }

    return payload


@pytest.fixture
def create_courier(base_url, courier_data):
    response = requests.post(f"{base_url}/api/v1/courier", json=courier_data, timeout=10)
    assert response.status_code == 201
    assert response.json() == {"ok": True}
    
    yield courier_data
    
    login_payload = {"login": courier_data["login"], "password": courier_data["password"]}
    login_response = requests.post(f"{base_url}/api/v1/courier/login", 
                                 json=login_payload, 
                                 timeout=5)
    assert login_response.status_code == 200
    login_data = login_response.json()
    assert len(login_data) == 1
    assert "id" in login_data
    courier_id = login_data["id"]
    delete_response = requests.delete(f"{base_url}/api/v1/courier/{courier_id}", timeout=5)
    assert delete_response.status_code == 200
    assert delete_response.json() == {"ok": True}


@pytest.fixture
def base_url():
    return "https://qa-scooter.praktikum-services.ru"


@pytest.fixture
def delete_courier(base_url):
    couriers_to_delete = []
    
    def create_and_register_courier(courier_data):
        response = requests.post(f"{base_url}/api/v1/courier", json=courier_data, timeout=10)
        assert response.status_code == 201
        assert response.json() == {"ok": True}
        couriers_to_delete.append({"login": courier_data["login"], "password": courier_data["password"]})
        return response
    
    yield create_and_register_courier
    
    for courier_data in couriers_to_delete:
        login = courier_data["login"]
        password = courier_data["password"]
        login_payload = {"login": login, "password": password}
        login_response = requests.post(f"{base_url}/api/v1/courier/login", 
                                     json=login_payload, 
                                     timeout=5)
        assert login_response.status_code == 200
        login_data = login_response.json()
        assert len(login_data) == 1
        assert "id" in login_data
        courier_id = login_data["id"]
        delete_response = requests.delete(f"{base_url}/api/v1/courier/{courier_id}", timeout=5)
        assert delete_response.status_code == 200
        assert delete_response.json() == {"ok": True}  