import pytest
import requests


@pytest.fixture
def base_url():
    return "https://qa-scooter.praktikum-services.ru"


@pytest.fixture
def create_courier():
    from helpers import register_new_courier_and_return_login_password
    courier = register_new_courier_and_return_login_password()
    yield courier
    # Удаление курьера после теста (если нужно)
    # login, password, name = courier
    # Можно добавить удаление через DELETE /courier/:id
    
    


@pytest.fixture
def cleanup_courier():
    couriers_to_delete = []
    yield couriers_to_delete
    # После каждого теста удаляем созданных курьеров
    for courier_data in couriers_to_delete:
        # Код для удаления
        pass