import pytest
import requests
import allure
from tests.data import ORDER_DATA, ORDER_COLORS


@allure.suite("Тесты API заказов")
class TestOrder:

    @allure.title("Тест создания заказа с разными цветами")
    @pytest.mark.parametrize("color", [
        ORDER_COLORS["BLACK"],
        ORDER_COLORS["GREY"],
        ORDER_COLORS["BOTH"],
        ORDER_COLORS["NONE"]
    ])
    def test_create_order_with_color(self, base_url, color):
        with allure.step(f"Создание заказа с цветом: {color}"):
            payload = {**ORDER_DATA, "color": color}
            response = requests.post(f"{base_url}/api/v1/orders", json=payload)
        
        with allure.step("Проверка успешного создания заказа"):
            assert response.status_code == 201
            response_data = response.json()
            assert len(response_data) == 1
            assert "track" in response_data
            assert isinstance(response_data["track"], int)

    @allure.title("Тест получения списка заказов")
    def test_get_orders_list(self, base_url):
        with allure.step("Получение списка заказов"):
            response = requests.get(f"{base_url}/api/v1/orders")
        
        with allure.step("Проверка ответа сервера"):
            assert response.status_code == 200
            response_data = response.json()
            assert "orders" in response_data
            assert isinstance(response_data["orders"], list)