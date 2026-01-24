import pytest
import requests
import allure


@allure.suite("Тесты API заказов")
class TestOrder:

    @allure.title("Тест создания заказа с разными цветами")
    @pytest.mark.parametrize("color", [
        ["BLACK"],
        ["GREY"],
        ["BLACK", "GREY"],
        []
    ])
    def test_create_order_with_color(self, base_url, color):
        with allure.step(f"Создание заказа с цветом: {color}"):
            payload = {
                "firstName": "Naruto",
                "lastName": "Uchiha",
                "address": "Konoha, 142 apt.",
                "metroStation": 4,
                "phone": "+7 800 355 35 35",
                "rentTime": 5,
                "deliveryDate": "2024-12-31",
                "comment": "Saske, come back to Konoha",
                "color": color
            }
            response = requests.post(f"{base_url}/api/v1/orders", json=payload)
        
        with allure.step("Проверка успешного создания заказа"):
            assert response.status_code == 201
            assert "track" in response.json()

    @allure.title("Тест получения списка заказов")
    def test_get_orders_list(self, base_url):
        with allure.step("Получение списка заказов"):
            response = requests.get(f"{base_url}/api/v1/orders")
        
        with allure.step("Проверка ответа сервера"):
            assert response.status_code == 200
            assert "orders" in response.json()
            assert isinstance(response.json()["orders"], list)