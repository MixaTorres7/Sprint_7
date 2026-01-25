import pytest
import requests
import random
import string
import allure


def generate_random_string(length: int) -> str:
    letters = string.ascii_lowercase
    return ''.join(random.choice(letters) for _ in range(length))


def generate_courier_data():
    """Метод генерации данных для нового курьера возвращает словарь с данными курьера."""
    login = generate_random_string(10)
    password = generate_random_string(10)
    first_name = generate_random_string(10)

    payload = {
        "login": login,
        "password": password,
        "firstName": first_name
    }

    return payload


def get_courier_data():
    """Метод создания нового курьера возвращает словарь с данными курьера."""
    return generate_courier_data()


def create_courier():
    """Метод создания нового курьера возвращает словарь с данными курьера (алиас для обратной совместимости)."""
    return get_courier_data()


@pytest.fixture
def create_courier(base_url):
    """Фикстура создания курьера с автоматическим удалением после теста."""
    # Генерируем данные курьера
    courier_data = generate_courier_data()
    
    # Создаем курьера на сервере
    response = requests.post(f"{base_url}/api/v1/courier", json=courier_data, timeout=10)
    
    # Возвращаем данные курьера
    yield courier_data
    
    # После теста удаляем курьера
    login_payload = {"login": courier_data["login"], "password": courier_data["password"]}
    try:
        login_response = requests.post(f"{base_url}/api/v1/courier/login", 
                                     json=login_payload, 
                                     timeout=5)
        if login_response.status_code == 200:
            courier_id = login_response.json()["id"]
            requests.delete(f"{base_url}/api/v1/courier/{courier_id}", timeout=5)
    except Exception:
        pass


@pytest.fixture
def base_url():
    return "https://qa-scooter.praktikum-services.ru"


@pytest.fixture
def delete_courier(base_url):
    """Фикстура для удаления курьера после теста"""
    couriers_to_delete = []
    
    yield couriers_to_delete
    
    # После каждого теста удаляем созданных курьеров
    for courier_data in couriers_to_delete:
        login = courier_data["login"]
        password = courier_data["password"]
        
        # Логинимся чтобы получить id
        login_payload = {"login": login, "password": password}
        try:
            login_response = requests.post(f"{base_url}/api/v1/courier/login", 
                                         json=login_payload, 
                                         timeout=5)
            if login_response.status_code == 200:
                courier_id = login_response.json()["id"]
                requests.delete(f"{base_url}/api/v1/courier/{courier_id}", timeout=5)
        except Exception:
            pass  